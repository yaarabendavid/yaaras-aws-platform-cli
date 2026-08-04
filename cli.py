
import click
from ec2_commands import list_cli_instances, launch_instance, start_instance, stop_instance, terminate_instance
from s3_commands import create_bucket, list_my_buckets, make_bucket_public, upload_file_to_bucket
from route53_commands import create_hosted_zone, list_my_zones, manage_dns_record

@click.group()
def cli():
    """Platform Engineering CLI"""
    pass

@cli.group()
def ec2():
    """Manage EC2 instances"""
    pass

@ec2.command()
def list():
    """Show only instances created via the CLI"""
    instances = list_cli_instances()
    if not instances:
        click.echo("No instances found with tag CreatedBy=platform-cli.")
    else:
        for inst in instances:
            click.echo(f"Instance ID: {inst['ID']} | Status: {inst['State']}")

@ec2.command()
@click.argument('name')
def launch(name):
    """Launch a new EC2 instance"""
    click.echo(f"Launching instance {name}...")
    try:
        instance_id = launch_instance(name)
        click.echo(f"Successfully launched instance: {instance_id}")
    except Exception as e:
        click.echo(f"Error launching instance: {e}")

@ec2.command()
@click.argument('instance_id')
def start(instance_id):
    """Start a CLI-created instance"""
    start_instance(instance_id)
    click.echo(f"Starting instance {instance_id}")

@ec2.command()
@click.argument('instance_id')
def terminate(instance_id):
    """Terminate an EC2 instance"""
    click.echo(f"Terminating instance {instance_id}...")
    try:
        status = terminate_instance (instance_id)
        click.echo(f"Instance {instance_id} is now: {status}")
    except Exception as e:
        click.echo(f"Error terminating instance: {e}")

cli.add_command(ec2)

@click.group()
def s3():
    """Commands for S3 buckets"""
    pass

@s3.command()
@click.argument('bucket_name')
@click.option('--public', is_flag=True, help='Make the bucket public')
def create(bucket_name, public):
    """Create a new S3 bucket (can be public or private)"""
    try:
        if public:
            confirmation = click.confirm("Warning: You are creating a PUBLIC bucket. Are you sure?")
            if not confirmation:
                click.echo("Creation cancelled.")
                return

        click.echo(f"Creating bucket {bucket_name}...")
        message = create_bucket(bucket_name)
        
        if public:
            make_bucket_public(bucket_name)
            click.echo(f"Bucket {bucket_name} is now PUBLIC.")
        else:
            click.echo(f"Bucket {bucket_name} is private (default).")
            
        click.echo(message)
    except Exception as e:
        click.echo(f"Error: {e}")

@s3.command()
def list():
    """List CLI-created buckets"""
    buckets = list_my_buckets()
    click.echo(f"Your buckets: {buckets}")

@s3.command()
@click.argument('bucket_name')
@click.argument('file_path')
def upload(bucket_name, file_path):
    """Upload a file to a CLI-created S3 bucket"""
    try:
        click.echo(f"Uploading {file_path} to {bucket_name}...")
        message = upload_file_to_bucket(bucket_name, file_path)
        click.echo(message)
    except Exception as e:
        click.echo(f"Error: {e}")

cli.add_command(s3)

@click.group()
def route53():
    """Commands for Route53 DNS"""
    pass

@route53.command()
@click.argument('zone_name')
def create_zone(zone_name):
    """Create a new Hosted Zone"""
    try:
        click.echo(f"Creating hosted zone {zone_name}...")
        message = create_hosted_zone(zone_name)
        click.echo(message)
    except Exception as e:
        click.echo(f"Error: {e}")

@route53.command()
def list_zones():
    """List CLI-created hosted zones"""
    zones = list_my_zones()
    click.echo(f"Your hosted zones: {zones}")

@route53.command()
@click.argument('zone_id')
@click.argument('record_name')
@click.argument('ip_address')
@click.option('--action', default='CREATE', help='Action: CREATE, UPSERT (update), or DELETE')
def record(zone_id, record_name, ip_address, action):
    """Manage DNS records in a CLI-created zone"""
    try:
        click.echo(f"Executing {action} for {record_name} in zone {zone_id}...")
        message = manage_dns_record(zone_id, record_name, 'A', ip_address, action.upper())
        click.echo(message)
    except Exception as e:
        click.echo(f"Error: {e}")

cli.add_command(route53)


if __name__ == '__main__':
    cli()