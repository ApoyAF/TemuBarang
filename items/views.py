from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from . import services

def home(request):
    if request.method == "POST":
        try:
            item, errors = services.make_item(
                request.POST.get("kategori"),
                request.POST.get("deskripsi"),
                request.FILES.get("foto"),
            )
        except Exception:
            messages.error(request, "Terjadi kesalahan, coba lagi.")
            return redirect("home")

        if errors:
            for e in errors:
                messages.error(request, e)
        else:
            messages.success(request, "Submit barang berhasil.")
        return redirect("home")

    context = {
        "items": services.get_all_items(request.GET.get("kategori")),
        "kategori_list": services.KATEGORI.items(),
        "is_admin": request.session.get("is_admin", False),
    }
    return render(request, "index.html", context)


@require_POST
def login_view(request):
    if services.check_admin(request.POST.get("username"), request.POST.get("password")):
        request.session["is_admin"] = True
    else:
        messages.error(request, "Username atau password salah.")
    return redirect("home")


@require_POST
def logout_view(request):
    request.session.flush()
    return redirect("home")


@require_POST
def delete_view(request, item_id):
    if request.session.get("is_admin"):
        services.delete_item(item_id)
    return redirect("home")