from django.urls import path, include

from batch_logs.views import BatchListView, BatchCreateView, BatchEditView, BatchDeleteView, BatchDetailView, \
    LogEntryCreateView, LogEntryEditView, LogEntryDeleteView, LogEntryDetailView, FinalNotesCreateView, \
    FinalNotesDetailView, FinalNotesEditView, FinalNotesDeleteView

app_name = 'batch_logs'

urlpatterns = [
    path('', BatchListView.as_view(), name='batch-list'),
    path('create/', BatchCreateView.as_view(), name='batch-create'),
    path('create/recipe/<int:recipe_pk>/', BatchCreateView.as_view(), name='batch-create-from-recipe'),
    path('<int:batch_pk>/', include([
        path('', BatchDetailView.as_view(), name='batch-details'),
        path('edit/', BatchEditView.as_view(), name='batch-edit'),
        path('delete/', BatchDeleteView.as_view(), name='batch-delete'),
        path('entry-create/', LogEntryCreateView.as_view(), name='log-entry-create'),
        path('<int:log_pk>/', include([
            path('', LogEntryDetailView.as_view(), name='log-entry-details'),
            path('edit/', LogEntryEditView.as_view(), name='log-entry-edit'),
            path('delete/', LogEntryDeleteView.as_view(), name='log-entry-delete'),
        ])),
        path('fn-create/', FinalNotesCreateView.as_view(), name='final-notes-create'),
        path('fn/<int:fn_pk>/', include([
            path('', FinalNotesDetailView.as_view(), name='final-notes-details'),
            path('edit/', FinalNotesEditView.as_view(), name='final-notes-edit'),
            path('delete/', FinalNotesDeleteView.as_view(), name='final-notes-delete'),
        ]))
    ]))
]