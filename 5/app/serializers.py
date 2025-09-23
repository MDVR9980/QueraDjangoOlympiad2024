import jdatetime

from rest_framework import serializers

from app.models import ChallengeItem


class ChallengeItemSerializer(serializers.ModelSerializer):
    is_done = serializers.SerializerMethodField()
    jalali_date_to_display = serializers.SerializerMethodField()

    class Meta:
        model = ChallengeItem
        fields = ("id", "title", "description", "is_done", "jalali_date_to_display")

    def get_is_done(self, obj):
        return obj.is_done

    def get_jalali_date_to_display(self, obj):
        if obj.date_to_display:
            jalali_date = jdatetime.date.fromgregorian(date=obj.date_to_display)
            return jalali_date.strftime("%Y/%m/%d")
        return None


class ChallengePostSerializer(serializers.Serializer):
    challenge_ids = serializers.ListField(child=serializers.IntegerField(), write_only=True)