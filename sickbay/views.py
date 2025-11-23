import json
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponseBadRequest
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.core.serializers.json import DjangoJSONEncoder
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from .models import Bed, Patient, Ward, BedState
from .forms import LoginForm, AdmitForm
from django.db.models import Q


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = LoginForm(request.POST or None)
    if request.method == "POST":
        if form.is_valid():
            user = form.cleaned_data['user']
            login(request, user)
            return redirect('dashboard')
    return render(request, "login.html", {"form": form})

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
@ensure_csrf_cookie
def dashboard(request):
    # prepare beds and wards for initial render
    beds = Bed.objects.select_related('patient').order_by('code')
    beds_list = []
    for b in beds:
        beds_list.append({
            "id": b.code,
            "ward": b.ward,
            "state": b.state,
            "patient": {
                "name": b.patient.name,
                "age": b.patient.age,
                "gender": b.patient.gender,
                "admitted": b.patient.admitted_at.strftime("%Y-%m-%d"),
                "diagnosis": b.patient.diagnosis,
            } if b.patient else None
        })
    wards = [{"id": w[0], "name": w[1]} for w in Ward.choices]
    context = {
        "beds_json": json.dumps(beds_list, cls=DjangoJSONEncoder),
        "wards_json": json.dumps(wards, cls=DjangoJSONEncoder),
    }
    return render(request, "dashboard.html", context)

# API endpoints
@login_required
def beds_api(request):
    q = request.GET.get('q', '').strip().lower()
    ward_filter = request.GET.get('ward', 'all')
    beds = Bed.objects.select_related('patient').order_by('code')
    if ward_filter and ward_filter != 'all':
        beds = beds.filter(ward=ward_filter)
    if q:
        beds = beds.filter(Q(bed_id__icontains=q) | Q(patient__name__icontains=q))
    data = []
    for b in beds:
        data.append({
            "id": b.code,
            "ward": b.ward,
            "state": b.state,
            "patient": {
                "name": b.patient.name,
                "age": b.patient.age,
                "gender": b.patient.gender,
                "admitted": b.patient.admitted_at.strftime("%Y-%m-%d"),
                "diagnosis": b.patient.diagnosis,
            } if b.patient else None
        })
    return JsonResponse({"beds": data})

@login_required
@require_POST
def admit_api(request):
    form = AdmitForm(request.POST)
    if not form.is_valid():
        return JsonResponse({"ok": False, "errors": form.errors}, status=400)
    name = form.cleaned_data['name']
    age = form.cleaned_data['age']
    gender = form.cleaned_data['gender']
    ward = form.cleaned_data['ward']
    diagnosis = form.cleaned_data['diagnosis']

    # find first available bed in ward
    bed = Bed.objects.filter(ward=ward, state=BedState.AVAILABLE).order_by('code').first()
    if not bed:
        return JsonResponse({"ok": False, "message": "No available bed in selected ward"}, status=400)
    patient = Patient.objects.create(name=name, age=age or None, gender=gender, diagnosis=diagnosis)
    bed.patient = patient
    bed.state = BedState.OCCUPIED
    bed.save()
    return JsonResponse({"ok": True, "bed": bed.code, "patient": patient.name})

@login_required
@require_POST
def discharge_api(request):
    bed_code = request.POST.get('bed')
    if not bed_code:
        return HttpResponseBadRequest("Need bed code")
    bed = get_object_or_404(Bed, code=bed_code)
    if bed.patient:
        # we keep patient record but remove link
        bed.patient = None
        bed.state = BedState.AVAILABLE
        bed.save()
        return JsonResponse({"ok": True, "message": "discharged"})
    return JsonResponse({"ok": False, "message": "No patient on this bed"}, status=400)

@login_required
@require_POST
def transfer_api(request):
    bed_code = request.POST.get('bed')
    if not bed_code:
        return HttpResponseBadRequest("Need bed")
    bed = get_object_or_404(Bed, code=bed_code)
    if bed.state != BedState.OCCUPIED or not bed.patient:
        return JsonResponse({"ok": False, "message": "No patient to transfer"}, status=400)
    # find any other available bed
    other = Bed.objects.filter(state=BedState.AVAILABLE).exclude(code=bed.code).first()
    if not other:
        return JsonResponse({"ok": False, "message": "No available target bed"}, status=400)
    other.patient = bed.patient
    other.state = BedState.OCCUPIED
    other.save()
    bed.patient = None
    bed.state = BedState.AVAILABLE
    bed.save()
    return JsonResponse({"ok": True, "to": other.code})

@login_required
def search_api(request):
    q = request.GET.get('q', '').strip()
    ward_filter = request.GET.get('ward', 'all')
    beds = Bed.objects.select_related('patient').order_by('code')
    if ward_filter and ward_filter != 'all':
        beds = beds.filter(ward=ward_filter)
    if q:
        beds = beds.filter(Q(bed_id__icontains=q) | Q(patient__name__icontains=q))
    data = []
    for b in beds:
        data.append({
            "id": b.code,
            "ward": b.ward,
            "state": b.state,
            "patient": {
                "name": b.patient.name,
                "age": b.patient.age,
            } if b.patient else None
        })
    return JsonResponse({"beds": data})
