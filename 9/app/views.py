from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated

from app.models import Project
from app.serializers import ProjectSerializer


class ProjectListView(ListAPIView):
    permission_classes = (IsAuthenticated, )
    serializer_class = ProjectSerializer
    queryset = Project.objects.all()
