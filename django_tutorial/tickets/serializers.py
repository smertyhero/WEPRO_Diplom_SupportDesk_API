
from rest_framework import serializers
from .models import Category, Ticket, Comment


class CategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = Category
        fields = ['id', 'name', 'description']


class TicketSerializer(serializers.ModelSerializer):

    author = serializers.ReadOnlyField(source='author.username')
    category_name = serializers.ReadOnlyField(source='category.name')

    class Meta:
        model = Ticket
        fields = [
            'id',
            'title',
            'description',
            'category',
            'category_name',
            'status',
            'author',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'status',
            'author',
            'created_at',
            'updated_at',
        ]


class CommentSerializer(serializers.ModelSerializer):

    author = serializers.ReadOnlyField(
        source='author.username'
    )

    class Meta:
        model = Comment
        fields = [
            'id',
            'ticket',
            'author',
            'text',
            'created_at',
        ]

        read_only_fields = [
            'id',
            'ticket',
            'author',
            'created_at',
        ]
