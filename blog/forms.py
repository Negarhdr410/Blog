from django import forms
from django.contrib.auth.models import User

from .models import Comment, Post, Account


class TicketForm(forms.Form):
    message = forms.CharField(widget=forms.Textarea, required=True)
    name = forms.CharField(max_length=250, required=True)
    email = forms.EmailField()
    phone = forms.CharField(max_length=11, required=True)
    subject = forms.CharField()

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        if phone:
            if not phone.isnumeric():
                raise forms.ValidationError("شماره تلفن عددی نیست!")
            else:
                return phone

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['name', 'body']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'نام'}),
            'body': forms.Textarea(attrs={'placeholder': 'متن'}),
        }

    def clean_name(self):
        name = self.cleaned_data['name']
        if name:
            if len(name)<3:
                raise forms.ValidationError("نام کوتاه است!")
            else:
                return name

class CreatePostForm(forms.ModelForm):
    image1 = forms.ImageField(label="تصویر اول")
    image2 = forms.ImageField(label="تصویر دوم")
    class Meta:
        model = Post
        fields = ['title','description', 'reading_time', 'category']

    def clean_title(self):
        title = self.cleaned_data['title']
        if title:
            if len(title)<3:
                raise forms.ValidationError("عنوان کوتاه است!")
            else:
                return title

    def clean_description(self):
        description = self.cleaned_data['description']
        if description:
            if len(description)<5:
                raise forms.ValidationError("توضیحات کوتاه است!")
            else:
                return description

class SearchForm(forms.Form):
    query = forms.CharField()

# class LoginForm(forms.Form):
#     username = forms.CharField(max_length=250, required=True)
#     password = forms.CharField(max_length=250, required=True ,widget=forms.PasswordInput)

class UserRegisterForm(forms.ModelForm):

    password = forms.CharField(min_length=8, widget=forms.PasswordInput, label="password")
    password2 = forms.CharField(min_length=8, widget=forms.PasswordInput, label="repeat password")

    class Meta:
        model = User
        fields = ['username','first_name','last_name', 'email']

    def clean_password2(self):
        cd = self.cleaned_data
        if cd['password'] != cd['password2']:
            raise forms.ValidationError("پسورد ها مطابقت ندارند!")
        return cd['password2']

class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name','last_name', 'email']

class AccountEditForm(forms.ModelForm):
    class Meta:
        model = Account
        fields = ['date_of_birth','bio', 'job', 'photo']