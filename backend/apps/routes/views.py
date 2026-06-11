from django.db.models import DecimalField, ExpressionWrapper, F, Sum, Value, Coalesce
from rest_framework import viewsets

from .models import TravelRoute
from .serializers import TravelRouteSerializer


class TravelRouteViewSet(viewsets.ModelViewSet):
    serializer_class = TravelRouteSerializer

    def get_queryset(self):
        queryset = (
            TravelRoute.objects.prefetch_related("stops__attraction", "bookings")
            .annotate(
                ticket_sum=Coalesce(Sum("stops__attraction__ticket_price"), Value(0)),
                estimated_total=ExpressionWrapper(
                    F("base_cost") + F("guide_fee") +
                    Coalesce(Sum("stops__attraction__ticket_price"), Value(0)),
                    output_field=DecimalField(max_digits=12, decimal_places=2),
                ),
            )
            .all()
        )
        status = self.request.query_params.get("status")
        city = self.request.query_params.get("city")
        min_price = self.request.query_params.get("min_price")
        max_price = self.request.query_params.get("max_price")
        ordering = self.request.query_params.get("ordering")

        if status:
            queryset = queryset.filter(status=status)
        if city:
            queryset = queryset.filter(city__icontains=city)
        if min_price:
            queryset = queryset.filter(estimated_total__gte=min_price)
        if max_price:
            queryset = queryset.filter(estimated_total__lte=max_price)
        if ordering == "price_asc":
            queryset = queryset.order_by("estimated_total", "id")
        elif ordering == "price_desc":
            queryset = queryset.order_by("-estimated_total", "-id")

        return queryset
