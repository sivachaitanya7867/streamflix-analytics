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
    
    # Upload files WITHOUT ACL (removed the ACL parameter)
    docs_folder = 'target'
    uploaded_files = 0
    
    for root, dirs, files in os.walk(docs_folder):
        for file in files:
            local_path = os.path.join(root, file)
            s3_path = os.path.relpath(local_path, docs_folder).replace('\\', '/')
            
            # Determine content type
            content_type = 'text/html' if file.endswith('.html') else 'application/json'
            if file.endswith('.css'):
                content_type = 'text/css'
            elif file.endswith('.js'):
                content_type = 'application/javascript'
            
            try:
                # Upload WITHOUT ACL parameter
                s3.upload_file(
                    local_path, 
                    bucket, 
                    s3_path,
                    ExtraArgs={'ContentType': content_type}
                )
                uploaded_files += 1
                if uploaded_files % 10 == 0:
                    print(f"Uploaded {uploaded_files} files...")
            except Exception as e:
                print(f"Error uploading {file}: {e}")
    
    print(f"Documentation uploaded! Total files: {uploaded_files}")
    print("Access may require updating bucket policy manually in AWS Console")
    return uploaded_files

if __name__ == "__main__":
    upload_docs_to_s3()