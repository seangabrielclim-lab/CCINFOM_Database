import mysql.connector
from query_status import STATUS_EMPTY, STATUS_ERROR, STATUS_NOT_EMPTY

FISCAL_QUARTERS = {
    1 : (1,2,3),
    2 : (4,5,6),
    3 : (7,8,9),
    4 : (10,11,12)
}
