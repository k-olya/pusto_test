from django.contrib import admin
from .models import Player, Boost, PlayerBoost


class PlayerBoostInline(admin.TabularInline):
    model = PlayerBoost
    extra = 1


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ("id", "player_id", "created_at", "first_login_at", "last_login_at", "points")
    inlines = [PlayerBoostInline]


@admin.register(Boost)
class BoostAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "description")


@admin.register(PlayerBoost)
class PlayerBoostAdmin(admin.ModelAdmin):
    list_display = ("id", "player", "boost", "amount")
