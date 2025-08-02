from django.shortcuts import render, redirect, get_object_or_404, HttpResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from datetime import datetime, date
from .forms import ReviewForm

from .models import*

def home_view(request):
    categories = Category.objects.all()
    popular_categories = PopularCategoryRestaurant.objects.all()
    return render(request, 'glav/home.html', {'categories': categories, 'popular_categories': popular_categories})

def category_dishes_view(request, category_id):
    category = get_object_or_404(Category, pk=category_id)
    dishes = Dish.objects.filter(category=category, is_available=True)
    return render(request, 'glav/category_dishes.html', {
        'category': category,
        'dishes': dishes,
    })

def popular_category_restaurants_view(request, category_id):
    category = get_object_or_404(PopularCategoryRestaurant, pk=category_id)
    restaurants = PopularRestaurant.objects.filter(category=category, is_active=True)
    return render(request, 'glav/popular_category_restaurants.html', {
        'category': category,
        'restaurants': restaurants,
    })

def restaurant_list_view(request):
    restaurants = PopularRestaurant.objects.all()
    return render(request, 'glav/restaurant_list.html', {'restaurants': restaurants})


def browse_menu_view(request):
    query = request.GET.get('q', '')
    categories = Category.objects.prefetch_related('dish_set')

    for category in categories:
        if query:
            category.filtered_dishes = category.dish_set.filter(name__icontains=query)
        else:
            category.filtered_dishes = category.dish_set.all()

    return render(request, 'glav/browse_menu.html', {'categories': categories, 'query': query})


def dish_detail(request, dish_id):
    dish = get_object_or_404(Dish, id=dish_id)
    reviews = dish.reviews.select_related('user').order_by('-created_at')
    if request.method == 'POST':
        if request.user.is_authenticated:
            form = ReviewForm(request.POST)
            if form.is_valid():
                review = form.save(commit=False)
                review.user = request.user
                review.dish = dish
                review.save()
                return redirect('dish_detail', dish_id=dish.id)
            else:
                messages.error(request, "Ошибка при добавлении отзыва.")
        else:
            return redirect('login')
    else:
        form = ReviewForm()

    return render(request, 'dish_detail.html', {
        'dish': dish,
        'reviews': reviews,
        'form': form
    })


def get_or_create_user_cart(user):
    cart, created = Cart.objects.get_or_create(user=user)
    return cart



@login_required
def add_to_cart(request, dish_id):
    dish = get_object_or_404(Dish, id=dish_id)
    quantity = int(request.POST.get('quantity', 1))
    
    cart = get_or_create_user_cart(request.user)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, dish=dish)

    if not created:
        cart_item.quantity+=quantity
    else:
        cart_item.quantity=quantity
    
    cart_item.save()
    return redirect('cart')

@login_required
def cart_view(request):
    cart = get_or_create_user_cart(request.user)
    cart_items = CartItem.objects.filter(cart=cart)
    
    cart_with_subtotals = []
    for item in cart_items:
        subtotal = item.dish.price * item.quantity
        cart_with_subtotals.append({
            'item': item,
            'subtotal': subtotal
        })

    total = sum(item['subtotal'] for item in cart_with_subtotals)

    user_orders = Order.objects.filter(customer=request.user).order_by('-created_at')

    return render(request, 'cart.html', {
        'cart_with_subtotals': cart_with_subtotals,
        'total': total,
        'user_orders': user_orders,
    })


@login_required
def remove_from_cart(request, dish_id):
    cart = get_or_create_user_cart(request.user)
    cart_item = get_object_or_404(CartItem, cart=cart, dish__id=dish_id)
    cart_item.delete()
    return redirect('cart')



@login_required
def checkout_view(request):
    cart = get_or_create_user_cart(request.user)
    cart_items = CartItem.objects.filter(cart=cart)
    if request.method == 'POST':
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        delivery_time_str = request.POST.get('delivery_time')

        if delivery_time_str:
            current_date = date.today()
            full_delivery_datetime = datetime.strptime(
                f"{current_date} {delivery_time_str}", "%Y-%m-%d %H:%M"
            )
        else:
            full_delivery_datetime = datetime.now()

        order = Order.objects.create(
            customer=request.user,
            phone=phone,
            address=address,
            delivery_time=full_delivery_datetime
        )
        messages.success(request, f"Заказ #{order.id} успешно оформлен!")
        return redirect('user_orders_view')

    return render(request, 'checkout.html', {'cart_items': cart_items})

@login_required
def user_orders_view(request):
    user_orders = Order.objects.filter(customer=request.user).order_by('-created_at')
    context = {
        'orders': user_orders,
    }
    return render(request, 'orders/my_orders.html', context)
