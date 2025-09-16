import boto3
from django.core.files.uploadedfile import UploadedFile
from lifie_backend.settings import AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, AWS_S3_REGION_NAME, \
    AWS_STORAGE_BUCKET_NAME
import io

class S3Service:
    def __init__(self) -> None:
        self.s3 = boto3.client(
            's3',
            aws_access_key_id=AWS_ACCESS_KEY_ID,
            aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
            region_name=AWS_S3_REGION_NAME
        )

    def get_pdf(self, s3_key: str):
        file_obj = self.s3.get_object(
            Bucket=AWS_STORAGE_BUCKET_NAME,
            Key=s3_key
        )
        return io.BytesIO(file_obj['Body'].read())

    def upload_pdf(self, file: UploadedFile | None, filename: str) -> None:
        self.s3.upload_fileobj(
            file,
            AWS_STORAGE_BUCKET_NAME,
            filename,
            ExtraArgs={"ContentType": "application/pdf"}
        )

    def delete_pdf_from_s3(self, s3_key: str):
        self.s3.delete_object(
            Bucket=AWS_STORAGE_BUCKET_NAME,
            Key=s3_key
        )