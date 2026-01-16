from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name_plural = "Kategoriyalar"

    def __str__(self):
        return self.name

class Product(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    image_url = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Mahsulotlar"

    def __str__(self):
        return self.name

class Booking(models.Model):
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True, null=True)
    persons = models.CharField(max_length=10)
    date = models.CharField(max_length=20)
    status_choices = [
        ('Kutilmoqda', 'Kutilmoqda'),
        ('Tasdiqlandi', 'Tasdiqlandi'),
        ('Bekor qilindi', 'Bekor qilindi'),
    ]
    status = models.CharField(max_length=20, choices=status_choices, default='Kutilmoqda')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Buyurtmalar"

    def __str__(self):
        return f"{self.name} - {self.date}"
