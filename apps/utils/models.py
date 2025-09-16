from django.db import models
import uuid
import django.utils.timezone
import os

class Vat(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    rate = models.CharField(max_length=3)
    rate_numerical = models.FloatField(default=0.0)
    name = models.CharField(max_length=3, default='0')

    def __str__(self):
        return self.rate
    
def unique_file_path(instance, filename):
    ext = filename.split('.')[-1]
    unique_name = f"{uuid.uuid4()}.{ext}"
    return os.path.join('D:/Lifie/lifie-backend/tmp/', unique_name)
    
class File(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, unique=True)
    object_uuid = models.UUIDField()
    s3_key = models.CharField(max_length=512, default='')
    original_filename = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(default=django.utils.timezone.now)

    def __str__(self):
        return self.original_filename