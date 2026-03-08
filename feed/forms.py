from django import forms
from .models import Post, Tag


class PostForm(forms.ModelForm):
    # Free-text tag input, comma-separated
    tag_input = forms.CharField(
        required=False,
        label='Tags',
        help_text='Comma-separated, e.g. anxiety, stress, academic',
        widget=forms.TextInput(attrs={'placeholder': 'anxiety, stress, academic'}),
    )

    class Meta:
        model = Post
        fields = ['title', 'content', 'image', 'is_published']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 8}),
        }
        help_texts = {
            'is_published': 'Uncheck to save as draft (not visible on the public feed).',
        }

    def save(self, commit=True):
        post = super().save(commit=commit)
        if commit:
            # Parse and create tags from comma-separated input
            raw_tags = self.cleaned_data.get('tag_input', '')
            tag_names = [t.strip().lower() for t in raw_tags.split(',') if t.strip()]
            tags = []
            for name in tag_names:
                tag, _ = Tag.objects.get_or_create(name=name)
                tags.append(tag)
            post.tags.set(tags)
        return post
