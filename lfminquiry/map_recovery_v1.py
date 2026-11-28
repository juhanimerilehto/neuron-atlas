"""Keep the numerical map protocol; replace only acceptance granularity under logged recovery."""
from lfminquiry import map_v1,row_acceptance_v1
map_v1.assess=row_acceptance_v1.assess
map_v1.replay_reviews=row_acceptance_v1.replay_reviews
if __name__=='__main__':map_v1.main()
