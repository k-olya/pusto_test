from django.db import models
from django.utils import timezone

# task 1

class Player(models.Model):
    player_id = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    first_login_at = models.DateTimeField(null=True, blank=True)
    last_login_at = models.DateTimeField(null=True, blank=True)
    points = models.PositiveIntegerField(default=0)

    def login(self):
        """Зачислить очки за вход и обновить дату входа"""
        now = timezone.now()
        if not first_login_at:
            self.first_login_at = now
        if not self.last_login_at or self.last_login_at.date() < now.date():
            self.points += 1
            self.last_login_at = now
            self.save()

    def add_boost(self, boost: "Boost", amount: int = 1):
        """Выдать игроку бусты"""
        player_boost, _ = PlayerBoost.objects.get_or_create(
            player=self, boost=boost, defaults={"amount": amount}
        )
        if not _:
            player_boost.amount += amount
            player_boost.save()

    def get_boosts(self):
        """Найти какие есть бусты у игрока"""
        return PlayerBoost.objects.filter(player=self)

    def has_boost(self, boost: "Boost"):
        """Проверить наличие буста у игрока"""
        try:
            player_boost = PlayerBoost.objects.get(player=self, boost=boost)
            return True
        except PlayerBoost.DoesNotExist:
            return False

    def remove_boost(self, boost: "Boost"):
        """Отобрать бусты"""
        try:
            player_boost = PlayerBoost.objects.get(player=self, boost=boost)
        except PlayerBoost.DoesNotExist:
            return
        player_boost.delete()

    def __str__(self):
        return f"Player #{self.id}"



class Boost(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class PlayerBoost(models.Model):
    player = models.ForeignKey(Player, on_delete=models.CASCADE, related_name="boosts")
    boost = models.ForeignKey(Boost, on_delete=models.CASCADE)
    amount = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ("player", "boost")

    def __str__(self):
        return f"{self.player} - {self.boost} x{self.amount}"

# task 2

class Level(models.Model):
    title = models.CharField(max_length=100)
    order = models.IntegerField(default=0)


class Prize(models.Model):
    title = models.CharField()


class PlayerLevel(models.Model):
    player = models.ForeignKey(Player, on_delete=models.CASCADE)
    level = models.ForeignKey(Level, on_delete=models.CASCADE)
    completed = models.DateField()
    is_completed = models.BooleanField(default=False)
    score = models.PositiveIntegerField(default=0)

    def complete(self):
        """Завершить уровень и наградить игрока призами"""
        self.completed = timezone.now()
        self.is_completed = True
        for level_prize in LevelPrize.objects.filter(level=self.level):
            PlayerPrize.objects.get_or_create(player=self.player, prize=level_prize.prize)


class LevelPrize(models.Model):
    level = models.ForeignKey(Level, on_delete=models.CASCADE)
    prize = models.ForeignKey(Prize, on_delete=models.CASCADE)
    # не имеет смысла, так как призы получают игроки, а не уровни
    #received = models.DateField()

class PlayerPrize(models.Model):
    player = models.ForeignKey(Player, on_delete=models.CASCADE)
    prize = models.ForeignKey(Prize, on_delete=models.CASCADE)
    received = models.DateField(auto_now_add=True)
