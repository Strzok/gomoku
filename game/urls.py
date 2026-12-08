
#from django.urls import re_path as url

from . import views
from django.urls import re_path, path



urlpatterns = [
    path('', views.index, name='index'),  # /game/
    re_path(r'^result/(?P<number>size10|size15|size20|size25|0|\d+)/$', views.result, name='result'),  # /game/result/size15
]
