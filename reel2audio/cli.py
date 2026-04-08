import click
from .validator import validate_and_clean
from .engine import download


@click.command()
@click.argument("url")
@click.option("-o", "--output-dir", default="./downloads", show_default=True, help="Output directory.")
@click.option("--cookies", default=None, type=click.Path(exists=True), help="Path to Netscape cookie file.")
@click.option("--overwrite", is_flag=True, default=False, help="Overwrite existing files.")
@click.option("-q", "--quiet", is_flag=True, default=False, help="Suppress progress output.")
@click.version_option(version="1.0.0")
def main(url, output_dir, cookies, overwrite, quiet):
    """Download Instagram Reels as M4A audio files."""
    valid, result = validate_and_clean(url)
    if not valid:
        click.echo(f"Error: {result}", err=True)
        raise SystemExit(1)

    click.echo(f"Downloading: {result}")
    outcome = download(result, output_dir=output_dir, cookies_path=cookies)

    if outcome["status"] == "success":
        click.echo(f"Saved: {outcome['file_path']}")
    else:
        click.echo(f"Error: {outcome['error_msg']}", err=True)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
