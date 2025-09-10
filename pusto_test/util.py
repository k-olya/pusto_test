import random
from django.utils import timezone
from pusto_test.models import Player, Level, Prize, PlayerLevel, LevelPrize, PlayerPrize


def load_test_data(num_players: int = 1000, batch_size: int = 1000):
    """Сгенерировать тестовые данные для num_players игроков (быстро через bulk_create)"""
    levels = []
    for i in range(1, 21):
        level, _ = Level.objects.get_or_create(
            title=f"Level {i}",
            defaults={"order": i}
        )
        levels.append(level)

    prizes = []
    for i in range(1, 11):
        prize, _ = Prize.objects.get_or_create(title=f"Prize {i}")
        prizes.append(prize)
    existing_lp = set(LevelPrize.objects.values_list("level_id", "prize_id"))
    new_lp = []
    for level in levels:
        for prize in random.sample(prizes, random.randint(1, 3)):
            if (level.id, prize.id) not in existing_lp:
                new_lp.append(LevelPrize(level=level, prize=prize))
    LevelPrize.objects.bulk_create(new_lp, batch_size=batch_size)

    new_players = [Player(player_id=f"player_{i+1}_{timezone.now()}") for i in range(num_players)]
    Player.objects.bulk_create(new_players, batch_size=batch_size)
    players = list(Player.objects.order_by("-id")[:num_players])

    new_pl, new_pp = [], []
    for player in players:
        for level in random.sample(levels, random.randint(5, 15)):
            is_completed = bool(random.getrandbits(1))
            pl = PlayerLevel(
                player=player,
                level=level,
                completed=timezone.now(),
                is_completed=is_completed,
                score=random.randint(0, 1000),
            )
            new_pl.append(pl)

            if is_completed:
                level_prizes = LevelPrize.objects.filter(level=level).select_related("prize")
                for lp in level_prizes:
                    new_pp.append(PlayerPrize(
                        player=player,
                        prize=lp.prize,
                        received=timezone.now()
                    ))

    PlayerLevel.objects.bulk_create(new_pl, batch_size=batch_size)
    PlayerPrize.objects.bulk_create(new_pp, batch_size=batch_size)

    print(f"Загружено {num_players} игроков, {len(levels)} уровней, {len(prizes)} призов")
