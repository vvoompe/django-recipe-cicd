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


class RecipeModelTest(TestCase):
    """Tests for Recipe model"""

    def setUp(self):
        self.category = Category.objects.create(name='Main Course')
        self.recipe = Recipe.objects.create(
            title='Spaghetti Bolognese',
            description='Classic Italian pasta dish',
            instructions='1. Cook pasta. 2. Make sauce. 3. Combine.',
            ingredients='Pasta, beef, tomatoes, onion, garlic',
            category=self.category
        )

    def test_recipe_creation(self):
        """Test that a Recipe instance is created correctly"""
        recipe = Recipe.objects.create(
            title='Pizza Margherita',
            description='Italian pizza',
            instructions='1. Make dough. 2. Add toppings. 3. Bake.',
            ingredients='Flour, tomato, mozzarella, basil',
            category=self.category
        )
        self.assertEqual(recipe.title, 'Pizza Margherita')
        self.assertIsNotNone(recipe.pk)

    def test_recipe_str(self):
        """Test __str__ method returns recipe title"""
        self.assertEqual(str(self.recipe), 'Spaghetti Bolognese')

    def test_recipe_title_max_length(self):
        """Test recipe title field max_length"""
        max_length = Recipe._meta.get_field('title').max_length
        self.assertEqual(max_length, 300)

    def test_recipe_category_foreign_key(self):
        """Test recipe has correct category relationship"""
        self.assertEqual(self.recipe.category, self.category)
        self.assertEqual(self.recipe.category.name, 'Main Course')

    def test_recipe_created_at_auto_set(self):
        """Test created_at is automatically set on creation"""
        self.assertIsNotNone(self.recipe.created_at)
        self.assertLessEqual(self.recipe.created_at, timezone.now())

    def test_recipe_updated_at_auto_set(self):
        """Test updated_at is automatically set on creation"""
        self.assertIsNotNone(self.recipe.updated_at)

    def test_recipe_updated_at_changes_on_save(self):
        """Test updated_at changes when recipe is saved"""
        old_updated_at = self.recipe.updated_at
        self.recipe.title = 'Spaghetti Bolognese Updated'
        self.recipe.save()
        self.recipe.refresh_from_db()
        self.assertGreaterEqual(self.recipe.updated_at, old_updated_at)

    def test_recipe_description_is_text_field(self):
        """Test description is a TextField that supports long text"""
        long_description = 'A' * 5000
        recipe = Recipe.objects.create(
            title='Test Recipe',
            description=long_description,
            instructions='Test instructions',
            ingredients='Test ingredients',
            category=self.category
        )
        self.assertEqual(len(recipe.description), 5000)

    def test_recipe_instructions_field(self):
        """Test instructions field stores text correctly"""
        instructions_text = '1. Step one\n2. Step two\n3. Step three'
        recipe = Recipe.objects.create(
            title='Test Recipe 2',
            description='Test',
            instructions=instructions_text,
            ingredients='Test',
            category=self.category
        )
        saved_recipe = Recipe.objects.get(pk=recipe.pk)
        self.assertEqual(saved_recipe.instructions, instructions_text)

    def test_recipe_ingredients_field(self):
        """Test ingredients field stores text correctly"""
        ingredients_text = 'Salt, pepper, olive oil'
        recipe = Recipe.objects.create(
            title='Test Recipe 3',
            description='Test',
            instructions='Test',
            ingredients=ingredients_text,
            category=self.category
        )
        saved_recipe = Recipe.objects.get(pk=recipe.pk)
        self.assertEqual(saved_recipe.ingredients, ingredients_text)

    def test_recipe_category_cascade_delete(self):
        """Test that recipes are deleted when category is deleted"""
        category = Category.objects.create(name='Temporary')
        Recipe.objects.create(
            title='Temp Recipe',
            description='Temp',
            instructions='Temp',
            ingredients='Temp',
            category=category
        )
        recipe_count_before = Recipe.objects.count()
        category.delete()
        recipe_count_after = Recipe.objects.count()
        self.assertEqual(recipe_count_after, recipe_count_before - 1)

    def test_recipes_related_to_category(self):
        """Test reverse relation from category to recipes"""
        recipes = self.category.recipes.all()
        self.assertIn(self.recipe, recipes)

    def test_recipe_ordering(self):
        """Test recipes are ordered by -created_at"""
        recipe2 = Recipe.objects.create(
            title='Newer Recipe',
            description='Test',
            instructions='Test',
            ingredients='Test',
            category=self.category
        )
        all_recipes = Recipe.objects.all()
        self.assertEqual(all_recipes[0], recipe2)

    def test_recipe_verbose_name(self):
        """Test recipe verbose name"""
        self.assertEqual(Recipe._meta.verbose_name, 'Recipe')

    def test_recipe_verbose_name_plural(self):
        """Test recipe verbose name plural"""
        self.assertEqual(Recipe._meta.verbose_name_plural, 'Recipes')

    def test_recipe_save_to_database(self):
        """Test that recipe is saved to database"""
        saved = Recipe.objects.get(pk=self.recipe.pk)
        self.assertEqual(saved.title, 'Spaghetti Bolognese')
        self.assertEqual(saved.description, 'Classic Italian pasta dish')
