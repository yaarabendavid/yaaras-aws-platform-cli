
import boto3

route53_client = boto3.client('route53')

def create_hosted_zone(zone_name):
    """יוצר Hosted Zone חדש עם תגית זיהוי"""
    import time
    response = route53_client.create_hosted_zone(
        Name=zone_name,
        CallerReference=str(time.time()),
        HostedZoneConfig={
            'Comment': 'Created by platform-cli',
            'PrivateZone': False
        }
    )
    
    zone_id = response['HostedZone']['Id'].split('/')[-1]
    
    route53_client.change_tags_for_resource(
        ResourceType='hostedzone',
        ResourceId=zone_id,
        AddTags=[
            {'Key': 'CreatedBy', 'Value': 'platform-cli'},
            {'Key': 'Owner', 'Value': 'Yaara'}
        ]
    )
    return f"Hosted Zone {zone_name} (ID: {zone_id}) created successfully."

def list_my_zones():
    """מציג רק את ה-Hosted Zones שנוצרו על ידי ה-CLI שלנו"""
    all_zones = route53_client.list_hosted_zones()['HostedZones']
    my_zones = []

    for zone in all_zones:
        zone_id = zone['Id'].split('/')[-1]
        try:
            tags = route53_client.list_tags_for_resource(
                ResourceType='hostedzone',
                ResourceId=zone_id
            )['ResourceTagSet']['Tags']
            
            for tag in tags:
                if tag['Key'] == 'CreatedBy' and tag['Value'] == 'platform-cli':
                    my_zones.append({'Name': zone['Name'], 'ID': zone_id})
        except:
            continue
            
    return my_zones

def manage_dns_record(zone_id, record_name, record_type, ip_address, action='CREATE'):
    """יוצר או מעדכן רשומת DNS רק אם ה-Zone שייך ל-CLI שלנו"""
    my_zones = list_my_zones()
    my_zone_ids = [z['ID'] for z in my_zones]
    
    if zone_id not in my_zone_ids:
        raise Exception(f"Error: Hosted Zone '{zone_id}' was not created by this CLI or does not exist.")
        
    response = route53_client.change_resource_record_sets(
        HostedZoneId=zone_id,
        ChangeBatch={
            'Comment': 'Managed by platform-cli',
            'Changes': [
                {
                    'Action': action, # 'CREATE', 'UPSERT' (update), or 'DELETE'
                    'ResourceRecordSet': {
                        'Name': record_name,
                        'Type': record_type,
                        'TTL': 300,
                        'ResourceRecords': [{'Value': ip_address}]
                    }
                }
            ]
        }
    )
    return f"DNS Record {record_name} ({action}) executed successfully."