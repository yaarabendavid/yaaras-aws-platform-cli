
import boto3

s3_client = boto3.client('s3')

def create_bucket(bucket_name):
    """יוצר Bucket חדש ומוסיף לו תגיות"""
    
    s3_client.create_bucket(Bucket=bucket_name)
    
    s3_client.put_bucket_tagging(
        Bucket=bucket_name,
        Tagging={
            'TagSet': [
                {'Key': 'CreatedBy', 'Value': 'platform-cli'},
                {'Key': 'Owner', 'Value': 'Yaara'}
            ]
        }
    )
    return f"Bucket {bucket_name} created successfully"

def list_my_buckets():
    """מציג רק את ה-Buckets שנוצרו על ידי ה-CLI שלנו"""
    
    all_buckets = s3_client.list_buckets()['Buckets']
    my_buckets = []

    for bucket in all_buckets:
        name = bucket['Name']
        try:
            tags = s3_client.get_bucket_tagging(Bucket=name)['TagSet']
            for tag in tags:
                if tag['Key'] == 'CreatedBy' and tag['Value'] == 'platform-cli':
                    my_buckets.append(name)
        except:
            continue
            
    return my_buckets

def make_bucket_public(bucket_name):
    """הופך באקט לציבורי על ידי ביטול החסימות של אמזון"""
    s3_client.put_public_access_block(
        Bucket=bucket_name,
        PublicAccessBlockConfiguration={
            'BlockPublicAcls': False,
            'IgnorePublicAcls': False,
            'BlockPublicPolicy': False,
            'RestrictPublicBuckets': False
        }
    )
    
    bucket_policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Sid": "PublicReadGetObject",
                "Effect": "Allow",
                "Principal": "*",
                "Action": "s3:GetObject",
                "Resource": f"arn:aws:s3:::{bucket_name}/*"
            }
        ]
    }
    
    import json
    s3_client.put_bucket_policy(
        Bucket=bucket_name,
        Policy=json.dumps(bucket_policy)
    )
    
def upload_file_to_bucket(bucket_name, file_path, object_name=None):
        my_buckets = list_my_buckets()
        if bucket_name not in my_buckets:
            raise Exception(f"Error: Bucket '{bucket_name}' was not created by this CLI or does not exist.")
        
        if object_name is None:
            object_name = file_path

        s3_client.upload_file(file_path, bucket_name, object_name)
        return f"File '{file_path}' successfully uploaded to bucket '{bucket_name}'."