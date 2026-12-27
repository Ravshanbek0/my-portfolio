from functools import partial

from django.db import transaction
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.ip import get_client_ip, hash_ip
from apps.common.throttles import (
    ContactGlobalDayThrottle,
    ContactHourThrottle,
    ContactMinuteThrottle,
)

from .serializers import ContactReceivedSerializer, ContactSerializer, clean_text
from .services import deliver, record_honeypot_hit


@extend_schema(
    tags=["contact"],
    summary="Xabar yuborish",
    request=ContactSerializer,
    responses={
        201: ContactReceivedSerializer,
        400: OpenApiResponse(
            description='{"errors": {"<maydon>": [{"code": "...", "message": "..."}]}}'
        ),
        429: OpenApiResponse(description="Juda ko'p so'rov (Retry-After sarlavhasi bilan)"),
    },
)
class ContactView(APIView):
    # Tartib: throttle -> honeypot -> validatsiya -> DB -> (commit'dan keyin) Telegram
    throttle_classes = [ContactMinuteThrottle, ContactHourThrottle, ContactGlobalDayThrottle]

    def post(self, request):
        data = request.data
        if isinstance(data, dict) and str(data.get("website") or "").strip():
            # Bot: 201 qaytaramiz (bilmasin), lekin saqlamaymiz va Telegramga yubormaymiz
            record_honeypot_hit()
            return Response({"status": "received"}, status=status.HTTP_201_CREATED)

        serializer = ContactSerializer(data=data)
        serializer.is_valid(raise_exception=True)

        with transaction.atomic():
            message = serializer.save(
                ip_hash=hash_ip(get_client_ip(request)),
                user_agent=clean_text(request.META.get("HTTP_USER_AGENT", ""), multiline=False)[
                    :300
                ],
            )
            # Commit'dan keyin yuboriladi; Telegram xatosi xabarni yo'qotmaydi va javobga ta'sir qilmaydi
            transaction.on_commit(partial(deliver, message.pk))

        return Response({"status": "received"}, status=status.HTTP_201_CREATED)
