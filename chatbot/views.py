from django.shortcuts import render
from django.contrib.auth.decorators import login_required


@login_required
def chatbot_view(request):

    response = ""

    if request.method == 'POST':

        query = request.POST.get('query')

        response = f"You typed: {query}"

    return render(
        request,
        'chatbot/chat.html',
        {'response': response}
    )