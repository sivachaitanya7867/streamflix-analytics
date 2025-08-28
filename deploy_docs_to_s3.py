import boto3
import os
import json

def upload_docs_to_s3():
    s3 = boto3.client('s3')
    bucket = 'streamflix-analytics-docs'
    
    print("Uploading dbt documentation to S3...")
    
    # Configure S3 bucket for static website hosting
    try:
        s3.put_bucket_website(
            Bucket=bucket,
            WebsiteConfiguration={
                'IndexDocument': {'Suffix': 'index.html'},
                'ErrorDocument': {'Key': 'error.html'}
            }
        )
        print("S3 website configuration set")
    except Exception as e:
        print(f"Website config: {e}")
    
    # Upload dbt docs files
    docs_folder = 'target'
    
    if not os.path.exists(docs_folder):
        print("Run 'dbt docs generate' first")
        return
    
    uploaded_files = 0
    for root, dirs, files in os.walk(docs_folder):
        for file in files:
            local_path = os.path.join(root, file)
            s3_path = os.path.relpath(local_path, docs_folder)
            
            # Determine content type
            content_type = 'text/html' if file.endswith('.html') else 'application/json'
            if file.endswith('.css'):
                content_type = 'text/css'
            elif file.endswith('.js'):
                content_type = 'application/javascript'
            
            try:
                s3.upload_file(
                    local_path, 
                    bucket, 
                    s3_path,
                    ExtraArgs={
                        'ContentType': content_type,
                        'ACL': 'public-read'
                    }
                )
                uploaded_files += 1
                if uploaded_files % 10 == 0:
                    print(f"Uploaded {uploaded_files} files...")
            except Exception as e:
                print(f"Error uploading {file}: {e}")
    
    # Make bucket publicly readable
    bucket_policy = {
        "Version": "2012-10-17",
        "Statement": [{
            "Sid": "PublicReadGetObject",
            "Effect": "Allow",
            "Principal": "*",
            "Action": "s3:GetObject",
            "Resource": f"arn:aws:s3:::{bucket}/*"
        }]
    }
    
    try:
        s3.put_bucket_policy(Bucket=bucket, Policy=json.dumps(bucket_policy))
        print("Bucket made publicly accessible")
    except Exception as e:
        print(f"Policy error: {e}")
    
    print(f"\nDocumentation deployed! Access at:")
    print(f"http://{bucket}.s3-website-us-east-1.amazonaws.com")
    print(f"Total files uploaded: {uploaded_files}")

if __name__ == "__main__":
    upload_docs_to_s3()