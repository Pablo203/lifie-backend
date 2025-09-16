from django.core.files.uploadedfile import UploadedFile
import filetype
from ..models import File
from .s3_services import S3Service
import clamd
from uuid import UUID
import os
import uuid

class FileService:
    def __init__(self, file: UploadedFile | None, object_id: UUID) -> None:
        self.file = file
        self.object_uuid = object_id
        self.s3_service = S3Service()

    def __get_unique_filename(self) -> str:
        return f"pdf/{uuid.uuid4()}.pdf"

    def get_file(self) -> File | None:
        try:
            file = File.objects.get(object_uuid=self.object_uuid)
        except File.DoesNotExist as ex:
            return None
        return file
    
    def get_file_from_AWS(self) -> bytes | None:
        try:
            file = File.objects.get(object_uuid=self.object_uuid)
        except File.DoesNotExist as ex:
            return None
        if file.s3_key:
            return self.s3_service.get_pdf(file.s3_key)
        return None

    def __check_file_for_viruses(self) -> bool:
        cd = clamd.ClamdUnixSocket()
        result = cd.instream(self.file)
        return result['stream'][0] == 'FOUND'

    def __check_file_too_large(self) -> bool:
        MB = 1024 * 1024
        max_file_size: int = 5 * MB
        return self.file.size > max_file_size

    def __check_file_type_is_pdf(self) -> bool:
        kind = filetype.guess(self.file.read(2048))
        self.file.seek(0)

        return kind is not None and kind.mime == 'application/pdf'
    
    def __save_file(self) -> None:
        S3_KEY = self.__get_unique_filename()
        self.s3_service.upload_pdf(self.file, S3_KEY)
        File.objects.create(
            object_uuid=self.object_uuid,
            s3_key=S3_KEY,
            original_filename=self.file.name
        )

    def __update_file(self) -> None:
        S3_KEY = self.__get_unique_filename()

        try:
            file = File.objects.get(
                object_uuid=self.object_uuid
            )
        except File.DoesNotExist:
            self.s3_service.upload_pdf(self.file, S3_KEY)
            File.objects.create(
                object_uuid=self.object_uuid,
                s3_key=S3_KEY,
                original_filename=self.file.name
            )
            return
        
        if file.s3_key:
            self.s3_service.delete_pdf_from_s3(file.s3_key)

        self.s3_service.upload_pdf(self.file, S3_KEY)
        
        file.s3_key=S3_KEY
        file.original_filename=self.file.name
        file.save()

    def delete_file_from_object(self) -> None:
        try:
            file = File.objects.get(
                object_uuid=self.object_uuid
            )
        except File.DoesNotExist:
            return
        
        if file.s3_key:
            self.s3_service.delete_pdf_from_s3(file.s3_key)
        file.delete()

    
    def handle_file_upload(self, update: bool=False) -> bool:
        if self.file == None:
            return False
        
        if self.__check_file_too_large():
            return False
        
        if not self.__check_file_type_is_pdf():
            return False
        
        # if self.__check_file_for_viruses():
        #     return False

        if not update:
            self.__save_file()
        else:
            self.__update_file()
        return True


