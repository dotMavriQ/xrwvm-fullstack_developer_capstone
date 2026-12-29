# Uncomment the required imports before adding the code

# from django.shortcuts import render
# from django.http import HttpResponseRedirect, HttpResponse
# from django.shortcuts import get_object_or_404, render, redirect
# from django.contrib import messages
# from datetime import datetime

from django.http import JsonResponse
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
import logging
import json
import requests
from django.views.decorators.csrf import csrf_exempt
from .models import CarMake, CarModel
from .populate import initiate
from .restapis import (
    analyze_review_sentiments, get_request, post_review)


# Get an instance of a logger
logger = logging.getLogger(__name__)

BACKEND_ERROR = {"status": 502, "message": "Dealership service unavailable"}


# Create your views here.

# Create a `login_request` view to handle sign in request
@csrf_exempt
def login_user(request):
    # Get username and password from request.POST dictionary
    data = json.loads(request.body)
    username = data['userName']
    password = data['password']
    # Try to check if provide credential can be authenticated
    user = authenticate(username=username, password=password)
    data = {"userName": username}
    if user is not None:
        # If user is valid, call login method to login current user
        login(request, user)
        data = {"userName": username, "status": "Authenticated"}
    return JsonResponse(data)


# Create a `logout_request` view to handle sign out request
def logout_request(request):
    # Terminate user session
    logout(request)
    # Return empty username
    data = {"userName": ""}
    return JsonResponse(data)


# Create a `registration` view to handle sign up request
@csrf_exempt
def registration(request):
    # Load JSON data from the request body
    data = json.loads(request.body)
    username = data['userName']
    if User.objects.filter(username=username).exists():
        return JsonResponse(
            {"userName": username, "error": "Already Registered"})
    logger.debug("%s is a new user", username)
    # Create the user, then log them in
    user = User.objects.create_user(
        username=username,
        password=data['password'],
        first_name=data['firstName'],
        last_name=data['lastName'],
        email=data['email'],
    )
    login(request, user)
    return JsonResponse({"userName": username, "status": "Authenticated"})


# Return the list of cars, adding the starter data on the first call
def get_cars(request):
    if not CarMake.objects.exists():
        initiate()
    car_models = CarModel.objects.select_related('car_make')
    cars = [{"CarModel": car_model.name, "CarMake": car_model.car_make.name}
            for car_model in car_models]
    return JsonResponse({"CarModels": cars})


# Return all dealerships, or only those in the given state
def get_dealerships(request, state="All"):
    endpoint = "/fetchDealers"
    if state != "All":
        endpoint += "/" + state
    dealerships = get_request(endpoint)
    if dealerships is None:
        return JsonResponse(BACKEND_ERROR)
    return JsonResponse({"status": 200, "dealers": dealerships})


# Return the details of one dealer
def get_dealer_details(request, dealer_id):
    dealership = get_request(f"/fetchDealer/{dealer_id}")
    if dealership is None:
        return JsonResponse(BACKEND_ERROR)
    return JsonResponse({"status": 200, "dealer": dealership})


# Return the reviews of one dealer, each with its sentiment
def get_dealer_reviews(request, dealer_id):
    reviews = get_request(f"/fetchReviews/dealer/{dealer_id}")
    if reviews is None:
        return JsonResponse(BACKEND_ERROR)
    for review_detail in reviews:
        result = analyze_review_sentiments(review_detail['review'])
        # Fall back to neutral if the analyzer cannot be reached
        review_detail['sentiment'] = (
            result['sentiment'] if result else "neutral")
    return JsonResponse({"status": 200, "reviews": reviews})


# Save a review. Only logged in users can post one
@csrf_exempt
def add_review(request):
    if request.user.is_anonymous:
        return JsonResponse({"status": 403, "message": "Unauthorized"})
    try:
        post_review(json.loads(request.body))
    except (ValueError, requests.RequestException) as err:
        logger.error("Posting the review failed: %s", err)
        return JsonResponse(
            {"status": 401, "message": "Error in posting review"})
    return JsonResponse({"status": 200})
