from django.contrib import admin

from .models import AccessRequest, AccessRequestAuditLog, CustomUser, System

for model in [AccessRequest, AccessRequestAuditLog, CustomUser, System]:
    admin.site.register(model)
