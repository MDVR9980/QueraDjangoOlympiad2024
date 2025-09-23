from datetime import date

from django.db import transaction
from django.db.models import OuterRef, Exists
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from app.models import ChallengeItem, ChallengeTransaction
from app.serializers import ChallengeItemSerializer, ChallengePostSerializer


class ChallengeListAPIView(ListAPIView):
    serializer_class = ChallengeItemSerializer
    permission_classes = (IsAuthenticated, )
    authentication_classes = (JWTAuthentication, )

    def get_queryset(self):
        return (
            ChallengeItem.objects.prefetch_related("transactions")
            .filter(date_to_display=date.today())
            .annotate(
                is_done=Exists(
                    ChallengeTransaction.objects.filter(
                        challenge_item=OuterRef("pk"), user=self.request.user
                    )
                )
            )
        )


class CreateChallengeTransactionView(APIView):
    serializer_class = ChallengePostSerializer
    permission_classes = (IsAuthenticated,)
    authentication_classes = (JWTAuthentication,)

    def post(self, request):
        user = request.user
        challenge_item_ids = request.data.getlist("challenge_item_ids")

        if not challenge_item_ids:
            return Response(
                data={"message": "challenge item ids are missing"},
                status=status.HTTP_400_BAD_REQUEST
            )

        challenge_items = ChallengeItem.objects.prefetch_related("transactions").filter(
            id__in=challenge_item_ids
        )

        with transaction.atomic():
            for challenge_item in challenge_items:
                if challenge_item.transactions.filter(user=user).exists():
                    return Response(
                        {"message": "you can do a challenge just once"},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                ChallengeTransaction.objects.create(
                    user=user, challenge_item=challenge_item
                )

        return Response(status=status.HTTP_201_CREATED)
