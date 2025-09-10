import csv
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, OpenApiResponse
from django.db import connection
from django.http import StreamingHttpResponse

class PlayerStatsDownloadView(APIView):
    @extend_schema(
        responses={
            200: OpenApiResponse(
                description="CSV report download",
            )
        }
    )
    def get(self, request):
        """CSV-выгрузка через SQL JOIN с потоковой выборкой (SQLite)"""

        sql = """
            SELECT
                p.player_id AS player_id,
                l.title AS level_title,
                pl.is_completed AS is_completed,
                COALESCE(GROUP_CONCAT(pr.title, ', '), '') AS prizes
            FROM pusto_test_playerlevel pl
            JOIN pusto_test_player p ON p.id = pl.player_id
            JOIN pusto_test_level l ON l.id = pl.level_id
            LEFT JOIN pusto_test_playerprize pp ON pp.player_id = pl.player_id
            LEFT JOIN pusto_test_levelprize lp ON lp.level_id = pl.level_id
            LEFT JOIN pusto_test_prize pr ON pr.id = pp.prize_id
            GROUP BY pl.id
            ORDER BY p.player_id, l.id
        """

        def row_generator():
            yield ["player_id", "level_title", "is_completed", "prizes"]

            with connection.cursor() as cursor:
                cursor.execute(sql)

                while True:
                    rows = cursor.fetchmany(1000)  # читаем по 1000 строк
                    if not rows:
                        break
                    for row in rows:
                        yield row

        class Echo:
            def write(self, value):
                return value

        writer = csv.writer(Echo())
        response = StreamingHttpResponse(
            (writer.writerow(row) for row in row_generator()),
            content_type="text/csv"
        )
        response["Content-Disposition"] = 'attachment; filename="players.csv"'
        return response
