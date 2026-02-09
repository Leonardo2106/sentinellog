import os
import json
import uuid
import click
import typer
import socket
import requests

from datetime import datetime ,timezone
from dotenv import load_dotenv
from typer.main import get_command
from urllib.parse import urlparse, urljoin
from typing import Optional

load_dotenv()

app = typer.Typer(no_args_is_help=True)

URL_API = str(os.getenv('URL_API', '')).rstrip('/')
USER_URL = str(os.getenv('USER_URL', '')).rstrip('/')

def _iso_now():
    return datetime.now(timezone.utc).isoformat()

def _host_from_url(url: str) -> str:
    parsed = urlparse(url)
    return parsed.hostname or '' # simple fallback

def _resolve_ip(host: str) -> Optional[str]:
    if not host:
        return None
    try:
        return socket.gethostbyname(host)
    except Exception:
        return None
    
def _blocked_endpoint(endpoint: str) -> bool:
    return endpoint.startswith('http://') or endpoint.startswith('https://')

@app.command()
def get(
    endpoint: str = typer.Argument(..., help="Endpoint relative, e.g. health or api/v1/status"),
    timeout: float = typer.Option(10.0, help="Reading timeout (s)"),
    no_send: bool = typer.Option(False, help="Do not POST the event to the API")
):
    """
    Collects a GET request at USER_URL/endpoint and sends the event to URL_API/logs/.
    """

    if not USER_URL or not URL_API:
        raise typer.BadParameter('Define USER_URL and URL_API in the .env file.')
    
    if _blocked_endpoint(endpoint):
        raise typer.BadParameter('Endpoint must be a relative path, not a full URL.')

    event_id = str(uuid.uuid4())
    timestamp = _iso_now()
    target_url = urljoin(USER_URL + '/', endpoint.lstrip('/'))

    log = {
        "event_id":event_id,
        "timestamp":timestamp,
        "event_type":"http_request",
        "source":"collector-cli",
        "target_url":target_url,
        "method":"GET",
    }
    
    try:
        response = requests.get(target_url, timeout=(3.05, timeout), stream=True)
        status_code = response.status_code

        target_host = _host_from_url(target_url)
        target_ip = _resolve_ip(target_host)

        elapsed_ms = int(response.elapsed.total_seconds() * 1000)
        response_bytes = int(response.headers.get('Content-Length') or 0)

        message = (
            'Request was successful.'
            if status_code == 200
            else 'The requested resource was not found.'
            if status_code == 404
            else f'Request failed with status code: {status_code}'
        )

        log.update(
            {
                "target_host":target_host,
                "target_ip":target_ip,
                "status_code":status_code,
                "elapsed_ms":elapsed_ms,
                "response_bytes":response_bytes,
                "message":message,
            }
        )

        typer.echo('========== Log collected ==========')
        typer.echo(json.dumps(log, ensure_ascii=False, indent=2))
        typer.echo('===================================')

        if no_send:
            typer.echo('No-send enabled: event not posted.')
            raise typer.Exit(code=0)

        post = requests.post(f'{URL_API}/logs/', json=log, timeout=(3.05, 10))

        if post.ok:
            typer.echo('Log was sent!')
        else:
            typer.echo(f'Failed: {post.status_code} -> {post.text}')
            raise typer.Exit(code=1)
    
    except requests.RequestException as e:
        log.update(
            {
                "event_type": "http_error",
                "error": str(e),
            }
        )

        typer.echo('========== Log collected ==========')
        typer.echo(json.dumps(log, ensure_ascii=False, indent=2))
        typer.echo('===================================')

        if not no_send and URL_API:
            try:
                requests.post(f'{URL_API}/logs/error/', json=log, timeout=(3.05, 10))
            except Exception:
                pass
        
        typer.echo(f'Network error: {e}')
        raise typer.Exit(code=2)
    
@click.group()
def cli():
    """Root CLI (Click)"""
    pass

cli.add_command(get_command(app), name='collector')

if __name__ == '__main__':
    cli()



