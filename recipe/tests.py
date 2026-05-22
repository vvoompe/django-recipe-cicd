from django.test import TestCase
from django.utils import timezone
from .models import Category, Recipe


class CategoryModelTest(TestCase):
    """Tests for Category model"""

    def setUp(self):
        self.category = Category.objects.create(name='Breakfast')

    def test_category_creation(self):
        """Test that a Category instance is created correctly"""
        category = Category.objects.create(name='Dessert')
        self.assertEqual(category.name, 'Dessert')
        self.assertIsNotNone(category.pk)

    def test_category_str(self):
        """Test __str__ method returns category name"""
        self.assertEqual(str(self.category), 'Breakfast')

    def test_category_iter(self):
        """Test __iter__ method returns iterator over category name"""
        result = list(self.category)
        self.assertEqual(result, ['Breakfast'])

    def test_category_iter_is_iterable(self):
        """Test that category instance is iterable"""
        names = [item for item in self.category]
        self.assertEqual(names, ['Breakfast'])

    def test_category_name_max_length(self):
        """Test category name field max_length"""
        max_length = Category._meta.get_field('name').max_length
        self.assertEqual(max_length, 200)

    def test_category_verbose_name(self):
        """Test category verbose name"""
        self.assertEqual(Category._meta.verbose_name, 'Category')

    def test_category_verbose_name_plural(self):
        """Test category verbose name plural"""
        self.assertEqual(Category._meta.verbose_name_plural, 'Categories')

    def test_category_save_to_database(self):
        """Test that category is saved to database"""
        category = Category.objects.create(name='Lunch')
        saved_category = Category.objects.get(pk=category.pk)
        self.assertEqual(saved_category.name, 'Lunch')

    def test_multiple_categories(self):
        """Test creating multiple categories"""
        Category.objects.create(name='Soup')
        Category.objects.create(name='Salad')
        # setUp creates 'Breakfast', so we have 3 total
        self.assertEqual(Category.objects.count(), 3)
