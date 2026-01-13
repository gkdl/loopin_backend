from django.urls import path
from .views import ForYouFeedView

app_name = 'reco'
urlpatterns = [
    path("feed/for-you/", ForYouFeedView.as_view()),
]
