# web-gateway (owned by web team, deploys on its own schedule)
def on_login(user, request, producer):
    producer.send("auth.login", {"user_id": user.id, "ip": request.remote_addr})
