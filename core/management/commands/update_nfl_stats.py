
import requests


from django.core.management.base import BaseCommand, CommandError
from core.models import Player, PlayerStat


ROSTER_URL = (

    "https://site.api.espn.com/apis/site/v2/"
    "sports/football/nfl/teams/{team}/roster"

)

STATS_URL = (


    "https://site.web.api.espn.com/apis/common/v3/"
    "sports/football/nfl/athletes/{player_id}/stats"
)

TEAMS = [

    "ari", "atl", "bal", "buf", "car", "chi",
    "cin", "cle", "dal", "den", "det", "gb",
    "hou", "ind", "jax", "kc", "lac", "lar",
    "lv", "mia", "min", "ne", "no", "nyg",
    "nyj", "phi", "pit", "sea", "sf", "tb",
    "ten", "wsh"

]


def get_number(value):

    try:

        return int(float(str(value).replace(",", "")))

    
    except (ValueError, TypeError):



        return 0


class Command(BaseCommand):

    help = "Import NFL player statistics from ESPN"

    def add_arguments(self, parser):

        parser.add_argument("--season", type=int, default=2026)

        parser.add_argument("--team", default="sea")


        parser.add_argument("--all-teams", action="store_true")

    def handle(self, *args, **options):

        season = options["season"]

        teams = (

            TEAMS if options["all_teams"]



            else [options["team"].lower()]
        )

        if any(team not in TEAMS for team in teams):

            raise CommandError("Invalid NFL team abbreviation.")

        session = requests.Session()
        total_saved = 0
        total_skipped = 0

        for team_code in teams:

            self.stdout.write(

                f"Importing {team_code.upper()} stats for {season}..."

            )

            try:
                response = session.get(
                    ROSTER_URL.format(team=team_code),

                    timeout=20
                )
                response.raise_for_status()

                roster = response.json()

            except (requests.RequestException, ValueError) as error:
                self.stderr.write(

                    f"Roster download failed for {team_code}: {error}"


                )
                continue

            team_data = roster.get("team", {})


            team_id = team_data.get("id")
            team_abbr = team_data.get(
                "abbreviation", team_code.upper()
            )

            if not team_id:
                self.stderr.write(


                    f"No team ID found for {team_code}"


                )
                continue

            athletes = [

                athlete

                for group in roster.get("athletes", [])
                for athlete in group.get("items", [])


            ]

            saved = 0

            skipped = 0

            for athlete in athletes:

                name = athlete.get("displayName")

                player_id = athlete.get("id")

                if not name or not player_id:


                    skipped += 1


                    continue

                player = Player.objects.filter(

                    name=name,

                    team__abbreviation__iexact=team_abbr


                ).first()

                if player is None:

                    skipped += 1

                    continue

                try:
                    response = session.get(

                        STATS_URL.format(player_id=player_id),

                        params={

                            "season": season,
                            "seasontype": 2

                        },

                        timeout=20



                    )

                    response.raise_for_status()

                    data = response.json()

                except (requests.RequestException, ValueError):

                    skipped += 1

                    continue

                values = {}

                found_season = False

                for category in data.get("categories", []):

                    names = category.get("names", [])

                    for record in category.get("statistics", []):

                        record_season = record.get(
                            "season", {}
                        ).get("year")

                        if str(record_season) != str(season):
                            continue

                        if str(record.get("teamId")) != str(team_id):

                            continue

                        found_season = True

                        for stat_name, stat_value in zip(


                            names, record.get("stats", [])
                        ):

                            number = get_number(stat_value)

                            if stat_name == "gamesPlayed":

                                values[stat_name] = max(

                                    values.get(stat_name, 0),

                                    number


                                )
                            else:
                                values[stat_name] = number

                if not found_season:
                    skipped += 1

                    continue

                touchdowns = (
                    values.get("passingTouchdowns", 0)
                    + values.get("rushingTouchdowns", 0)
                    + values.get("receivingTouchdowns", 0)
                )

                PlayerStat.objects.update_or_create(
                    player=player,
                    season=season,
                    defaults={

                        "games_played": values.get("gamesPlayed", 0),
                        "passing_yards": values.get("passingYards", 0),
                        "rushing_yards": values.get("rushingYards", 0),
                        "receiving_yards": values.get("receivingYards", 0),
                        "touchdowns": touchdowns,
                    }
                )

                saved += 1

            total_saved += saved


            total_skipped += skipped

            self.stdout.write(
                self.style.SUCCESS(

                    f"{team_abbr}: Saved {saved} records. "
                    f"Skipped {skipped} players."


                )



            )


        session.close()

        self.stdout.write(

            self.style.SUCCESS(

                f"Finished {season}: Saved {total_saved} records. "
                f"Skipped {total_skipped} players."


            )

            
        )
