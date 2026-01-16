from django.core.management.base import BaseCommand
from v_burger_restaurant.models import Category, Product
from django.utils.text import slugify

class Command(BaseCommand):
    help = 'Seeds the database with premium data and images'

    def handle(self, *args, **kwargs):
        # Clear existing data
        Product.objects.all().delete()
        Category.objects.all().delete()

        menu_items = [
            # Burgers
            ('Golden Classic', 'Yumshoq bulochka, sharbatli mol go\'shti, yangi salat bargi va maxsus Viva sousi.', 12.00, 'Burgers', 'https://images.unsplash.com/photo-1568901346375-23c9450c58cd?q=80&w=800'),
            ('Monster Cheese', 'Ikki qavatli go\'sht, erigan cheddar va mozzarella pishloqlari portlashi.', 15.00, 'Burgers', 'https://images.unsplash.com/photo-1550547660-d9450f859349?q=80&w=800'),
            ('BBQ King', 'Dudlangan bekon, piyoz halqalari va shirin BBQ sousi bilan mukammal ta\'m.', 16.50, 'Burgers', 'https://images.unsplash.com/photo-1594212699903-ec8a3eca50f5?q=80&w=800'),
            ('Spicy Chicken', 'Qovurilgan tovuq go\'shti, achchiq mayo va jalapeno qalampiri.', 11.00, 'Burgers', 'https://images.unsplash.com/photo-1513185158878-8d8c196b7f81?q=80&w=800'),
            ('Avocado Vegan', "O'simlik asosidagi kotlet, yangi avokado va mahsus ziravorlar.", 13.50, 'Burgers', 'https://images.unsplash.com/photo-1525059696034-4967a8e1dca2?q=80&w=800'),
            
            # Pizzas
            ('Margherita Supreme', 'Yangi reyhan, pomidor va yuqori sifatli mozzarella pishlog\'i.', 18.00, 'Pizzas', 'https://images.unsplash.com/photo-1604382354936-07c5d9983bd3?q=80&w=800'),
            ('Pepperoni Feast', 'Achchiq pepperoni va ikki qavatli pishloq bilan haqiqiy lazzat.', 21.00, 'Pizzas', 'https://images.unsplash.com/photo-1534308983496-4fabb1a015ee?q=80&w=800'),
            ('Quattro Formaggi', 'To\'rt xil turdagi asl italyan pishloqlari va sarimsoq yog\'i.', 23.00, 'Pizzas', 'https://images.unsplash.com/photo-1513104890138-7c749659a591?q=80&w=800'),
            ('Truffle Mushroom', 'Yovvoyi qo\'ziqorinlar, tryufel yog\'i va yangi ko\'katlar.', 25.00, 'Pizzas', 'https://images.unsplash.com/photo-1571407970349-bc81e7e96d47?q=80&w=800'),
            
            # Steaks
            ('Premium Ribeye', '300g eng yaxshi sifatli go\'sht, maxsus ziravorlar bilan pishirilgan.', 45.00, 'Steaks', 'https://images.unsplash.com/photo-1546241072-48010ad2862c?q=80&w=800'),
            ('Filet Mignon', 'Eng yumshoq go\'sht bo\'lagi, qizil vino sousi bilan.', 52.00, 'Steaks', 'https://images.unsplash.com/photo-1558030006-450675393462?q=80&w=800'),
            ('Lamb Special', 'Grilda pishirilgan qo\'y go\'shti, rozmarin va yalpiz bilan.', 42.00, 'Steaks', 'https://images.unsplash.com/photo-1544025162-d76694265947?q=80&w=800'),
            
            # Salads
            ('Caesar Deluxe', 'Grilda pishirilgan tovuq, parmezan va klassik sezar sousi.', 14.00, 'Salads', 'https://images.unsplash.com/photo-1550304943-4f24f54ddde9?q=80&w=800'),
            ('Greek Fresh', 'Feta pishlog\'i, zaytun va limon yog\'i qo\'shilgan yangi salat.', 12.00, 'Salads', 'https://images.unsplash.com/photo-1540189549336-e6e99c3679fe?q=80&w=800'),
            
            # Beverages
            ('Mint Lemonade', 'Yangi siqilgan limon va yalpiz barglari bilan tetiklantiruvchi ichimlik.', 5.00, 'Beverages', 'https://images.unsplash.com/photo-1513558161293-cdaf765ed2fd?q=80&w=800'),
            ('Iced Caramel', 'Sovuq kofe, boy karamel va sut bilan.', 6.50, 'Beverages', 'https://images.unsplash.com/photo-1517701604599-bb29b565090c?q=80&w=800'),
            ('Classic Cola', 'Muzdek klassik kola.', 3.00, 'Beverages', 'https://images.unsplash.com/photo-1622483767028-3f66f32aef97?q=80&w=800'),
        ]

        for name, desc, price, cat_name, img_url in menu_items:
            category, _ = Category.objects.get_or_create(name=cat_name, defaults={'slug': slugify(cat_name)})
            Product.objects.create(
                name=name,
                description=desc,
                price=price,
                category=category,
                image_url=img_url
            )

        self.stdout.write(self.style.SUCCESS(f'Successfully seeded {len(menu_items)} products and categories.'))
