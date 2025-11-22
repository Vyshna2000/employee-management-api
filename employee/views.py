from django.shortcuts import render

# Create your views here.
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.filters import SearchFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.http import HttpResponse
import csv

from .models import Employee
from .serializer import EmployeeSerializer

class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.all().order_by('id')
    serializer_class = EmployeeSerializer

    # Enable filtering by department (exact) and search by name (icontains)
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_fields = ['department']           # ?department=HR
    search_fields = ['name']                    # ?search=alice

    # Optional: override create to give a nicer response
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response({'message': 'Employee created', 'employee': serializer.data},
                        status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'])
    def export(self, request):
        """
        GET /employees/export/?format=csv  OR ?format=json
        """
        fmt = request.GET.get('format', 'json').lower()
        qs = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(qs, many=True)

        if fmt == 'json':
            return Response(serializer.data)

        if fmt == 'csv':
            # Build CSV response
            response = HttpResponse(content_type='text/csv')
            response['Content-Disposition'] = 'attachment; filename="employees.csv"'
            writer = csv.writer(response)
            writer.writerow(['id', 'name', 'email', 'age', 'department'])
            for e in serializer.data:
                writer.writerow([e['id'], e['name'], e['email'], e['age'], e['department']])
            return response

        return Response({'error': 'format must be csv or json'}, status=400)
