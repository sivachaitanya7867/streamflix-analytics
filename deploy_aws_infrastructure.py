import boto3
import time
import json

def create_aws_infrastructure():
    """Deploy complete AWS infrastructure for StreamFlix Analytics"""
    
    # Initialize AWS clients
    rds = boto3.client('rds')
    s3 = boto3.client('s3')
    ec2 = boto3.client('ec2')
    
    print("Creating StreamFlix Analytics AWS Infrastructure...")
    
    # 1. Create RDS PostgreSQL Instance
    try:
        print("Creating RDS PostgreSQL instance...")
        rds_response = rds.create_db_instance(
            DBInstanceIdentifier='streamflix-analytics-db',
            DBInstanceClass='db.t3.micro',
            Engine='postgres',
            EngineVersion='15.8',
            MasterUsername='streamflix_admin',
            MasterUserPassword='StreamFlix2024!Analytics',
            AllocatedStorage=20,
            StorageType='gp2',
            BackupRetentionPeriod=7,
            MultiAZ=False,
            PubliclyAccessible=True,
            DeletionProtection=False,
            StorageEncrypted=True
        )
        print("RDS instance creation initiated. This takes 10-15 minutes...")
    except Exception as e:
        print(f"RDS creation: {e}")
    
    # 2. Create S3 Buckets
    buckets = [
        'streamflix-analytics-data',
        'streamflix-analytics-docs',
        'streamflix-analytics-airflow'
    ]
    
    for bucket in buckets:
        try:
            s3.create_bucket(Bucket=bucket)
            print(f"Created S3 bucket: {bucket}")
        except Exception as e:
            print(f"Bucket {bucket}: {e}")
    
    # 3. Create EC2 Instance for Airflow
    try:
        print("Creating EC2 instance for Airflow...")
        
        # Create security group
        sg_response = ec2.create_security_group(
            GroupName='streamflix-airflow-sg',
            Description='Security group for StreamFlix Airflow'
        )
        
        sg_id = sg_response['GroupId']
        
        # Add security group rules
        ec2.authorize_security_group_ingress(
            GroupId=sg_id,
            IpPermissions=[
                {
                    'IpProtocol': 'tcp',
                    'FromPort': 22,
                    'ToPort': 22,
                    'IpRanges': [{'CidrIp': '0.0.0.0/0'}]
                },
                {
                    'IpProtocol': 'tcp',
                    'FromPort': 8080,
                    'ToPort': 8080,
                    'IpRanges': [{'CidrIp': '0.0.0.0/0'}]
                }
            ]
        )
        
        # Launch EC2 instance
        ec2_response = ec2.run_instances(
            ImageId='ami-0c55b159cbfafe1d0',  # Ubuntu 20.04 LTS
            MinCount=1,
            MaxCount=1,
            InstanceType='t3.medium',
            KeyName='streamflix-key',  # You'll need to create this key pair
            SecurityGroupIds=[sg_id],
            UserData='''#!/bin/bash
                apt update
                apt install -y python3-pip docker.io
                pip3 install apache-airflow[postgres,s3]
                systemctl start docker
                systemctl enable docker
            '''
        )
        
        instance_id = ec2_response['Instances'][0]['InstanceId']
        print(f"EC2 instance created: {instance_id}")
        
    except Exception as e:
        print(f"EC2 creation: {e}")
    
    print("Infrastructure deployment initiated. Check AWS Console for status.")
    return True

if __name__ == "__main__":
    create_aws_infrastructure()