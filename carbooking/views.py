from django.shortcuts import render

# Create your views here.
def show_car(request):
    car = car.objects.all()

    result = ""
    for c in car:
        result += c.name + "<br>"
    return render(result)