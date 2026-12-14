"""The default run date on both kinds of cron timetable.

Airflow 3 schedules a cron string with `CronTriggerTimetable`, whose logical
date is the run time; Airflow 2 used `CronDataIntervalTimetable`, whose logical
date is the start of the previous day. An empty `run_date` must give the day
before the run on both, so here the timetables themselves say when each
scheduled run is due and what its data interval is, as the scheduler asks them.
"""

from datetime import timedelta

import pendulum
import pytest

from airflow.timetables.base import TimeRestriction
from airflow.timetables.interval import CronDataIntervalTimetable
from airflow.timetables.trigger import CronTriggerTimetable

from airflow.providers.anomalo.operators.anomalo import default_run_date


@pytest.mark.parametrize(
    "timetable",
    [
        CronTriggerTimetable("0 1 * * *", timezone="UTC"),
        CronDataIntervalTimetable("0 1 * * *", timezone="UTC"),
    ],
    ids=["cron-trigger", "cron-data-interval"],
)
def test_default_run_date_is_the_day_before_each_scheduled_run(timetable):
    restriction = TimeRestriction(
        earliest=pendulum.datetime(2026, 11, 28, tz="UTC"), latest=None, catchup=True
    )
    last_interval = None
    for _ in range(3):
        info = timetable.next_dagrun_info(
            last_automated_data_interval=last_interval, restriction=restriction
        )
        context = {"data_interval_end": info.data_interval.end}

        assert default_run_date(context) == info.run_after.date() - timedelta(1)
        last_interval = info.data_interval
