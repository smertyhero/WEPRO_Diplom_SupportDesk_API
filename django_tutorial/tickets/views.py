
from django.shortcuts import get_object_or_404

from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated

from drf_spectacular.utils import (
    extend_schema,
    OpenApiParameter,
    OpenApiTypes,
)

from .models import Ticket, Category
from .serializers import (
    TicketSerializer,
    CategorySerializer,
    CommentSerializer
)


# HELPER: TICKET ACCESS

def get_user_tickets(user):
    if user.role == 'manager':
        return Ticket.objects.all()

    return Ticket.objects.filter(author=user)


# TICKET LIST AND CREATE

@extend_schema(
    methods=['GET'],
    parameters=[
        OpenApiParameter(
            name='status',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            description='Filter tickets by status'
        ),
        OpenApiParameter(
            name='category',
            type=OpenApiTypes.INT,
            location=OpenApiParameter.QUERY,
            description='Filter tickets by category ID'
        ),
        OpenApiParameter(
            name='search',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            description='Search tickets by title'
        ),
        OpenApiParameter(
            name='ordering',
            type=OpenApiTypes.STR,
            location=OpenApiParameter.QUERY,
            description='Sort by created_at or -created_at'
        ),
        OpenApiParameter(
            name='page',
            type=OpenApiTypes.INT,
            location=OpenApiParameter.QUERY,
            description='Pagination page number'
        ),
    ],
    responses={200: TicketSerializer(many=True)}
)
@extend_schema(
    methods=['POST'],
    request=TicketSerializer,
    responses={201: TicketSerializer}
)
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def ticket_list_create(request):

    if request.method == 'GET':

        tickets = get_user_tickets(request.user)

        filter_status = request.query_params.get('status')
        filter_category = request.query_params.get('category')
        search = request.query_params.get('search')
        ordering = request.query_params.get('ordering')

        if filter_status:
            tickets = tickets.filter(status=filter_status)

        if filter_category:
            tickets = tickets.filter(category_id=filter_category)

        if search:
            tickets = tickets.filter(title__icontains=search)

        if ordering == 'created_at':
            tickets = tickets.order_by('created_at')
        else:
            tickets = tickets.order_by('-created_at')

        paginator = PageNumberPagination()
        paginator.page_size = 10

        page = paginator.paginate_queryset(tickets, request)

        serializer = TicketSerializer(page, many=True)

        return paginator.get_paginated_response(serializer.data)

    # POST: CREATE TICKET

    allowed_fields = {'title', 'description', 'category'}
    forbidden_fields = set(request.data.keys()) - allowed_fields

    if forbidden_fields:
        return Response(
            {
                'error': 'You cannot set these fields: '
                + ', '.join(sorted(forbidden_fields))
            },
            status=status.HTTP_403_FORBIDDEN
        )

    serializer = TicketSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save(author=request.user)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


# TICKET DETAIL

@extend_schema(
    methods=['GET'],
    responses={200: TicketSerializer}
)
@extend_schema(
    methods=['PATCH'],
    request=TicketSerializer,
    responses={200: TicketSerializer}
)
@extend_schema(
    methods=['DELETE'],
    responses={204: None}
)
@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def ticket_detail(request, pk):

    queryset = get_user_tickets(request.user)
    ticket = get_object_or_404(queryset, pk=pk)

    # GET

    if request.method == 'GET':
        serializer = TicketSerializer(ticket)
        return Response(serializer.data)

    # PATCH

    if request.method == 'PATCH':

        if request.user.role != 'manager':

            if ticket.status != 'new':
                return Response(
                    {'error': 'Only new tickets can be edited'},
                    status=status.HTTP_403_FORBIDDEN
                )

            allowed_fields = {
                'title',
                'description',
                'category'
            }

            forbidden_fields = (
                set(request.data.keys()) - allowed_fields
            )

            if forbidden_fields:
                return Response(
                    {
                        'error': 'You cannot change these fields: '
                        + ', '.join(sorted(forbidden_fields))
                    },
                    status=status.HTTP_403_FORBIDDEN
                )

        serializer = TicketSerializer(
            ticket,
            data=request.data,
            partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response(
                serializer.data,
                status=status.HTTP_200_OK
            )

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    # DELETE

    if request.method == 'DELETE':

        if request.user.role != 'manager':
            if ticket.status != 'new':
                return Response(
                    {'error': 'You cannot delete this ticket'},
                    status=status.HTTP_403_FORBIDDEN
                )

        ticket.delete()

        return Response(status=status.HTTP_204_NO_CONTENT)


# CATEGORY LIST

@extend_schema(
    responses=CategorySerializer(many=True)
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def category_list(request):

    categories = Category.objects.all()

    serializer = CategorySerializer(
        categories,
        many=True
    )

    return Response(serializer.data)


# TICKET COMMENTS

@extend_schema(
    methods=['GET'],
    responses={200: CommentSerializer(many=True)}
)
@extend_schema(
    methods=['POST'],
    request=CommentSerializer,
    responses={201: CommentSerializer}
)
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def ticket_comments(request, pk):

    tickets = get_user_tickets(request.user)
    ticket = get_object_or_404(tickets, pk=pk)

    # GET COMMENTS

    if request.method == 'GET':

        comments = ticket.comments.all()

        serializer = CommentSerializer(
            comments,
            many=True
        )

        return Response(serializer.data)

    # POST COMMENT

    serializer = CommentSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save(
            ticket=ticket,
            author=request.user
        )

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )
