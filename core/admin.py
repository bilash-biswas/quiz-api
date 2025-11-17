# core/admin.py
from django.contrib import admin
from django.utils.html import format_html
from .models import *

class OptionInline(admin.TabularInline):
    model = Option
    extra = 4
    min_num = 2
    max_num = 6

class UserAnswerInline(admin.TabularInline):
    model = UserAnswer
    extra = 0
    readonly_fields = ['answered_at']
    can_delete = False

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'subject_count', 'total_questions', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'icon', 'color')
        }),
        ('Metadata', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )

    def subject_count(self, obj):
        return obj.subjects.count()
    subject_count.short_description = 'Subjects'

    def total_questions(self, obj):
        return Question.objects.filter(subject__category=obj, is_active=True).count()
    total_questions.short_description = 'Total Questions'

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'total_questions', 'priority', 'is_active']
    list_filter = ['category', 'is_active']
    search_fields = ['name', 'description']
    list_editable = ['priority', 'is_active']
    fieldsets = (
        ('Basic Information', {
            'fields': ('category', 'name', 'description')
        }),
        ('Settings', {
            'fields': ('total_questions', 'priority', 'is_active')
        }),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('category')

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['truncated_question_text', 'subject', 'question_type', 'difficulty', 'marks', 'is_active', 'created_at']
    list_filter = ['subject', 'question_type', 'difficulty', 'is_active', 'created_at']
    search_fields = ['question_text', 'explanation']
    list_editable = ['is_active', 'marks']
    readonly_fields = ['created_at', 'updated_at']
    inlines = [OptionInline]
    fieldsets = (
        ('Basic Information', {
            'fields': ('subject', 'question_text', 'question_type', 'difficulty')
        }),
        ('Scoring', {
            'fields': ('marks', 'negative_marks')
        }),
        ('Additional Information', {
            'fields': ('explanation', 'is_active')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def truncated_question_text(self, obj):
        return obj.question_text[:100] + '...' if len(obj.question_text) > 100 else obj.question_text
    truncated_question_text.short_description = 'Question Text'

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('subject')

class SubjectInline(admin.TabularInline):
    model = Quiz.subjects.through
    extra = 1
    verbose_name = "Subject"
    verbose_name_plural = "Subjects"

@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ['title', 'total_questions', 'time_limit', 'total_marks', 'negative_marking', 'is_published', 'created_at']
    list_filter = ['is_published', 'negative_marking', 'created_at']
    search_fields = ['title', 'description']
    list_editable = ['is_published', 'time_limit']
    readonly_fields = ['created_at']
    filter_horizontal = ['subjects']
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description')
        }),
        ('Quiz Settings', {
            'fields': ('total_questions', 'time_limit', 'total_marks', 'negative_marking')
        }),
        ('Publication', {
            'fields': ('is_published',)
        }),
        ('Metadata', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )

    def get_inlines(self, request, obj=None):
        if obj:
            return [SubjectInline]
        return []

@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ['user', 'quiz', 'score', 'total_marks', 'time_taken', 'is_completed', 'started_at']
    list_filter = ['is_completed', 'quiz', 'started_at']
    search_fields = ['user__username', 'user__email', 'quiz__title']
    readonly_fields = ['started_at', 'completed_at', 'time_taken']
    inlines = [UserAnswerInline]
    fieldsets = (
        ('Attempt Information', {
            'fields': ('user', 'quiz')
        }),
        ('Results', {
            'fields': ('score', 'total_marks', 'time_taken', 'is_completed')
        }),
        ('Timestamps', {
            'fields': ('started_at', 'completed_at'),
            'classes': ('collapse',)
        }),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'quiz')

@admin.register(UserAnswer)
class UserAnswerAdmin(admin.ModelAdmin):
    list_display = ['user', 'question', 'is_correct', 'marks_obtained', 'answered_at']
    list_filter = ['is_correct', 'answered_at']
    search_fields = ['attempt__user__username', 'question__question_text']
    readonly_fields = ['answered_at']
    filter_horizontal = ['selected_options']

    def user(self, obj):
        return obj.attempt.user
    user.short_description = 'User'

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('attempt__user', 'question')

@admin.register(UserProgress)
class UserProgressAdmin(admin.ModelAdmin):
    list_display = ['user', 'subject', 'attempted_questions', 'correct_answers', 'accuracy_percentage', 'last_attempt']
    list_filter = ['subject', 'last_attempt']
    search_fields = ['user__username', 'user__email', 'subject__name']
    readonly_fields = ['last_attempt']
    fieldsets = (
        ('Progress Information', {
            'fields': ('user', 'subject')
        }),
        ('Statistics', {
            'fields': ('total_questions', 'attempted_questions', 'correct_answers', 'accuracy')
        }),
        ('Timestamps', {
            'fields': ('last_attempt',),
            'classes': ('collapse',)
        }),
    )

    def accuracy_percentage(self, obj):
        return f"{obj.accuracy:.1f}%"
    accuracy_percentage.short_description = 'Accuracy'

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'subject')

# In core/admin.py - Fix the DiscussionAdmin class
@admin.register(Discussion)
class DiscussionAdmin(admin.ModelAdmin):
    list_display = ['user', 'truncated_title', 'truncated_comment', 'reply_count', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'title', 'comment']
    readonly_fields = ['created_at']
    fieldsets = (
        ('Discussion Content', {
            'fields': ('user', 'title', 'comment', 'parent')
        }),
        ('Engagement', {
            'fields': ('likes', 'dislikes', 'bookmarks'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('is_active', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def truncated_title(self, obj):
        return obj.title[:50] + '...' if len(obj.title) > 50 else obj.title
    truncated_title.short_description = 'Title'

    def truncated_comment(self, obj):
        return obj.comment[:50] + '...' if len(obj.comment) > 50 else obj.comment
    truncated_comment.short_description = 'Comment'

    def reply_count(self, obj):
        return obj.replies.count()
    reply_count.short_description = 'Replies'

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user')

@admin.register(Option)
class OptionAdmin(admin.ModelAdmin):
    list_display = ['truncated_option_text', 'question', 'is_correct', 'order']
    list_filter = ['is_correct']
    search_fields = ['option_text', 'question__question_text']
    list_editable = ['is_correct', 'order']
    fieldsets = (
        ('Option Information', {
            'fields': ('question', 'option_text', 'is_correct', 'order')
        }),
    )

    def truncated_option_text(self, obj):
        return obj.option_text[:100] + '...' if len(obj.option_text) > 100 else obj.option_text
    truncated_option_text.short_description = 'Option Text'

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('question')

# Custom admin site configuration
admin.site.site_header = "BCS Preparation Admin"
admin.site.site_title = "BCS Preparation Admin Portal"
admin.site.index_title = "Welcome to BCS Preparation Admin Portal"

# Action functions
def make_published(modeladmin, request, queryset):
    queryset.update(is_published=True)
make_published.short_description = "Mark selected quizzes as published"

def make_unpublished(modeladmin, request, queryset):
    queryset.update(is_published=False)
make_unpublished.short_description = "Mark selected quizzes as unpublished"

def activate_questions(modeladmin, request, queryset):
    queryset.update(is_active=True)
activate_questions.short_description = "Activate selected questions"

def deactivate_questions(modeladmin, request, queryset):
    queryset.update(is_active=False)
deactivate_questions.short_description = "Deactivate selected questions"

# Add actions to models
QuizAdmin.actions = [make_published, make_unpublished]
QuestionAdmin.actions = [activate_questions, deactivate_questions]

# Custom filters
class HasExplanationFilter(admin.SimpleListFilter):
    title = 'has explanation'
    parameter_name = 'has_explanation'

    def lookups(self, request, model_admin):
        return (
            ('yes', 'Has explanation'),
            ('no', 'No explanation'),
        )

    def queryset(self, request, queryset):
        if self.value() == 'yes':
            return queryset.exclude(explanation='')
        if self.value() == 'no':
            return queryset.filter(explanation='')
        return queryset

QuestionAdmin.list_filter += (HasExplanationFilter,)

class CompletedAttemptFilter(admin.SimpleListFilter):
    title = 'completion status'
    parameter_name = 'completion_status'

    def lookups(self, request, model_admin):
        return (
            ('completed', 'Completed'),
            ('in_progress', 'In Progress'),
        )

    def queryset(self, request, queryset):
        if self.value() == 'completed':
            return queryset.filter(is_completed=True)
        if self.value() == 'in_progress':
            return queryset.filter(is_completed=False)
        return queryset

QuizAttemptAdmin.list_filter += (CompletedAttemptFilter,)