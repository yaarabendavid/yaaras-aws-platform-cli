
# AWS Platform Engineering CLI

A Python CLI tool to manage AWS resources (EC2, S3, Route53) with built-in security, safety constraints, and automated tagging.

## Prerequisites
- Python 3.8+
- AWS CLI configured with proper permissions (`aws configure`)

## Installation
1. Clone the repository:
  ```bash
git clone https://github.com/yaarabendavid/yaaras-aws-platform-cli.git
cd yaaras-aws-pyton-ex
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

Usage examples:
EC2
Launch instance: python cli.py ec2 launch <ami-name>

List instances: python cli.py ec2 list

Start instance: python cli.py ec2 start <instance-id>

Stop instance: python cli.py ec2 stop <instance-id>

Terminate instance: python cli.py ec2 terminate <instance-id>

S3
Create private bucket: python cli.py s3 create <bucket-name>

Create public bucket: python cli.py s3 create <bucket-name> --public

Upload file: python cli.py s3 upload <bucket-name> <file-path>

List buckets: python cli.py s3 list

Route53
Create Hosted Zone: python cli.py route53 create-zone <zone-name>

List zones: python cli.py route53 list-zones

Manage records: python cli.py route53 record <zone-id> <record-name> <ip-address> --action CREATE

Tagging convention
CreatedBy: platform-cli
Owner: Yaara

Cleanup instructions:
Terminate EC2 instances, empty and delete S3 buckets, and delete Route53 Hosted Zones after testing.
