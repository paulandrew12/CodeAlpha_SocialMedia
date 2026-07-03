"""Post and comment forms."""
from django import forms

from .models import Comment, Post


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ("body", "image")
        widgets = {
            "body": forms.Textarea(attrs={
                "class": "form-control", "rows": 3,
                "placeholder": "What's happening?", "maxlength": 1000,
            }),
            "image": forms.ClearableFileInput(attrs={"class": "form-control", "accept": "image/*"}),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ("body",)
        widgets = {
            "body": forms.TextInput(attrs={
                "class": "form-control", "placeholder": "Add a comment…", "maxlength": 500,
            }),
        }
