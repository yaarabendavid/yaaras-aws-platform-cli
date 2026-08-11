
import boto3

ec2_client = boto3.client('ec2')

ssm_client = boto3.client('ssm')

def list_cli_instances():
    response = ec2_client.describe_instances()
    instances = []
    for reservation in response['Reservations']:
        for instance in reservation['Instances']:
            state = instance['State']['Name']
            if state in ['pending', 'running', 'stopping', 'stopped']:
                tags = instance.get('Tags', [])
                for tag in tags:
                    if tag['Key'] == 'CreatedBy' and tag['Value'] == 'yaara-task-cli':
                        instances.append({
                            'ID': instance['InstanceId'],
                            'State': state
                        })
                        break
    return instances

def get_latest_ubuntu_ami():
    response = ssm_client.get_parameters(
        Names=['/aws/service/canonical/ubuntu/server/22.04/stable/current/amd64/hvm/ebs-gp2/ami-id']
    )
    return response['Parameters'][0]['Value']

def launch_instance(instance_name):
    current_instances = list_cli_instances()
    active_instances = [i for i in current_instances if i['State'] in ['running', 'pending']]
    if len(active_instances) >= 2:
        raise Exception("Error: Cannot create more than 2 active instances created by this CLI.")
    
    response = ec2_client.run_instances(
        ImageId=get_latest_ubuntu_ami(), 
        InstanceType='t2.micro',
        MinCount=1,
        MaxCount=1,
        TagSpecifications=[{
            'ResourceType': 'instance',
            'Tags': [
                {'Key': 'Name', 'Value': instance_name},
                {'Key': 'CreatedBy', 'Value': 'yaara-task-cli'},
                {'Key': 'Owner', 'Value': 'Yaara'}
            ]
        }]
    )
    return response['Instances'][0]['InstanceId']

def start_instance(instance_id):
    ec2_client.start_instances(InstanceIds=[instance_id])
    return "started"

def stop_instance(instance_id):
    ec2_client.stop_instances(InstanceIds=[instance_id])
    return "stopped"

def terminate_instance(instance_id):
    response = ec2_client.terminate_instances(InstanceIds=[instance_id])
    return response['TerminatingInstances'][0]['CurrentState']['Name']