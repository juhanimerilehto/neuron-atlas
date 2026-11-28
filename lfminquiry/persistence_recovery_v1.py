"""Keep native persistence measurements; apply the same versioned row-validity acceptance."""
from lfminquiry import persistence_v1,row_acceptance_v1
persistence_v1.assess=row_acceptance_v1.assess
persistence_v1.replay_reviews=row_acceptance_v1.replay_reviews
if __name__=='__main__':persistence_v1.main()
