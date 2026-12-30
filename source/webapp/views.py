from pathlib import Path
from django.http import FileResponse, Http404, HttpResponse, HttpResponseNotAllowed
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from urllib.parse import urlencode
from django.urls import reverse, reverse_lazy
from webapp.forms import SimpleSearchForm, FilesForm
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from webapp.models import Files
from django.db.models import Q
import uuid
from django.shortcuts import get_object_or_404, render


def can_view_file(user, file):
    if file.visibility == Files.Visibility.PUBLIC:
        return True
    if not user.is_authenticated:
        return False
    return file.author_id == user.id or user.has_perm("webapp.view_files")


class FilesAvailableView(LoginRequiredMixin, ListView):
    model = Files
    context_object_name = "files"
    template_name = "file/available.html"
    paginate_by = 10
    ordering = ["-created_at"]

    def get_queryset(self):
        user = self.request.user
        if user.has_perm("webapp.view_files"):
            return Files.objects.all().order_by("-created_at")
        return Files.objects.filter(Q(visibility=Files.Visibility.PUBLIC) | Q(author=user)).order_by("-created_at")


class FilesDownloadView(View):
    def get(self, request, pk):
        file = Files.objects.filter(pk=pk).first()
        if file is None or not can_view_file(request.user, file):
            raise Http404
        return FileResponse(file.file.open("rb"), as_attachment=True, filename=Path(file.file.name).name, )


class FilesListView(ListView):
    model = Files
    context_object_name = 'files'
    template_name = 'file/index.html'
    paginate_by = 10
    ordering = ['-created_at']

    def get_search_form(self):
        return SimpleSearchForm(self.request.GET)

    def get_search_value(self):
        if self.form.is_valid():
            return self.form.cleaned_data['search']
        return None

    def get(self, request, *args, **kwargs):
        self.form = self.get_search_form()
        self.search_value = self.get_search_value()
        return super().get(request, *args, **kwargs)

    def get_context_data(self, *args, **kwargs):
        context = super().get_context_data(*args, **kwargs)
        context['form'] = self.form
        if self.search_value:
            context['query'] = urlencode({'search': self.search_value})
            context['search'] = self.search_value
        return context

    def get_queryset(self):
        queryset = super().get_queryset().filter(visibility=Files.Visibility.PUBLIC)
        if self.search_value:
            queryset = queryset.filter(title__icontains=self.search_value)
        return queryset


class FilesDetailView(DetailView):
    model = Files
    context_object_name = 'file'
    template_name = 'file/file_view.html'

    def get_object(self, queryset=None):
        file = super().get_object(queryset)
        if not can_view_file(self.request.user, file):
            raise Http404
        return file

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['allowed_users'] = self.object.allowed_users.all()
        return context


def file_detail_by_token(request, token):
    file_obj = get_object_or_404(Files, token_url=token, visibility=Files.Visibility.LINK, )
    return render(request, "file/file_view.html", {"file": file_obj, "allowed_users": file_obj.allowed_users.all()})


class FilesCreateView(CreateView):
    model = Files
    form_class = FilesForm
    template_name = 'file/file_create.html'

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        obj = form.instance
        if self.request.user.is_authenticated:
            obj.author = self.request.user
            if obj.visibility == Files.Visibility.LINK and not obj.token_url:
                obj.token_url = uuid.uuid4()
        else:
            obj.author = None
            obj.visibility = Files.Visibility.PUBLIC
            obj.token_url = None
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('webapp:file_view', kwargs={'pk': self.object.pk})


class FilesUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Files
    form_class = FilesForm
    template_name = 'file/file_update.html'

    def test_func(self):
        file = self.get_object()
        user = self.request.user
        is_author = (file.author_id is not None and file.author_id == user.id)
        has_permission = user.has_perm("webapp.change_files")
        return is_author or has_permission

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["user"] = self.request.user
        return kwargs

    def form_valid(self, form):
        if form.instance.visibility == Files.Visibility.LINK and not form.instance.token_url:
            form.instance.token_url = uuid.uuid4()
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('webapp:file_view', kwargs={'pk': self.object.pk})


class FilesDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Files
    context_object_name = 'file'
    success_url = reverse_lazy('webapp:file_list')
    template_name = 'file/file_delete.html'

    def test_func(self):
        file = self.get_object()
        user = self.request.user
        is_author = (file.author_id is not None and file.author_id == user.id)
        has_permission = user.has_perm("webapp.delete_files")
        return is_author or has_permission


@ensure_csrf_cookie
def get_token_view(request, *args, **kwargs):
    if request.method == 'GET':
        return HttpResponse()
    return HttpResponseNotAllowed('Only GET request are allowed')
