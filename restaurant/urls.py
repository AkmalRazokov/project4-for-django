from .views import *
from django.urls import path


urlpatterns = [
    path("", home_view, name='home'),
    path('category/<int:category_id>/', category_dishes_view, name='category_dishes'),
    path('popular-category/<int:category_id>/', popular_category_restaurants_view, name='popular_category_restaurants'),
    path('restaurants/', restaurant_list_view, name='restaurant_list'),
    path('browse-menu/', browse_menu_view, name='browse_menu'),
    path('dish/<int:dish_id>/', dish_detail, name='dish_detail'),

    path('cart/', cart_view, name='cart'),
    path('add-to-cart/<int:dish_id>/', add_to_cart, name='add_to_cart'),
    path('remove-from-cart/<int:dish_id>/', remove_from_cart, name='remove_from_cart'),

    path('checkout/', checkout_view, name='checkout_view'),
    path('my-orders/', user_orders_view, name='user_orders_view'),
]