class JobSource:

    source_type = None

    def fetch_jobs(self, source_config):
        raise NotImplementedError(
            "Each job source must implement fetch_jobs()."
        )

    def normalize_job(self, raw_job, source_config):
        raise NotImplementedError(
            "Each job source must implement normalize_job()."
        )