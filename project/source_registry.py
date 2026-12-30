from job_sources.base_source import JobSource
from job_sources.ats_api_source import ATSApiSource


class SourceRegistry:

    def __init__(self):
        self.sources = {}

        self.register(
            ATSApiSource.source_type,
            ATSApiSource()
        )

    def register(self, source_type, source):
        if not isinstance(source, JobSource):
            raise TypeError("Source must inherit from JobSource.")

        self.sources[source_type] = source

    def get_source(self, source_type):
        return self.sources.get(source_type)

    def get_supported_source_types(self):
        return list(self.sources.keys())

    def load_active_sources(self, connection):
        cursor = connection.cursor()

        sql = """
            SELECT
                source_id,
                company_id,
                source_name,
                source_url,
                source_type
            FROM job_sources
            WHERE active = 'YES'
        """

        cursor.execute(sql)

        sources = []

        for row in cursor.fetchall():
            sources.append({
                "source_id": row[0],
                "company_id": row[1],
                "source_name": row[2],
                "source_url": row[3],
                "source_type": row[4]
            })

        cursor.close()

        return sources