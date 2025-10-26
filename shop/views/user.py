from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.mixins import LoginRequiredMixin
from shop.forms import RegisterForm
from django.views.generic import View
from shop.models import Order
from shop.utils import Cart
from django.contrib import messages

class ProfileUserView(LoginRequiredMixin, View):
    def get(self, request):
        cart = Cart(request)
        orders = Order.objects.filter(user=request.user)
        orders_with_total = []
        for order in orders:
            orders_with_total.append({
                "order": order,
                'total': order.get_total()
            })
        data = {
            "path": "Profile",
            "cart_count": cart.get_count(),
            "orders_with_total": orders_with_total
        }
        return render(request, 'shop/profile.html', context=data)
    
    def post(self, request):
        user = request.user
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')

        if first_name and last_name:
            user.first_name = first_name
            user.last_name = last_name
            user.save()
            messages.success(request, "Profile updated successfully.")
        else:
            messages.warning(request, "Please provide both first and last names.")

        return redirect('profile')

class ChangePasswordView(LoginRequiredMixin, View):
    def post(self, request):
        user = request.user
        old_password = request.POST.get('old_password')
        new_password1 = request.POST.get('new_password1')
        new_password2 = request.POST.get('new_password2')

        if not user.check_password(old_password):
            return redirect('profile')

        if new_password1 and new_password1 == new_password2:
            user.set_password(new_password1)
            user.save()
            login(request, user)
        return redirect('dashboard')

class LoginUserView(View):
    def get(self, request):
        data = {
            "path": "Login"
        }
        return render(request, 'shop/login.html', context=data)
    
    def post(self, request):
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, "Logged in successfully.")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
            return redirect('login_user')

def logout_user(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect('dashboard')

def register_user(request):
    form = RegisterForm()
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            first_name = form.cleaned_data.get('first_name')
            last_name = form.cleaned_data.get('last_name')
            username = form.cleaned_data.get('username')
            email = form.cleaned_data.get('email')
            reset_password = form.cleaned_data.get('reset_password')

            user = User.objects.create_user(first_name=first_name, last_name=last_name, username=username, email=email)
            user.set_password(reset_password)
            user.save()
            messages.success(request, "Registration successful. Please log in.")
            return redirect('login_user')
        else:
            messages.error(request, "Registration failed. Please correct the errors below.")
            return redirect('register_user')

    data = {
        "path": "Register",
        "form": form
    }
    return render(request, 'shop/register.html', context=data)