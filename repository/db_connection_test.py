import mysql.connector
import os
from dotenv import load_dotenv


load_dotenv()


class DBConnection:
    # Connect to the database
    def __init__(self, host, user, password, database):
        self.host = host or os.getenv("DB_HOST")
        self.user = user or os.getenv("DB_USER")
        self.password = password or os.getenv("DB_PASSWORD")
        self.database = database or os.getenv("DB_NAME")

    def get_connection(self):
        try:
            # Attempt to connect to the database
            connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            return connection
        except mysql.connector.Error as err:
            raise Exception(f"Connection Error: {err}")


class InteractDB(DBConnection):
    def __init__(self, host=None, user=None, password=None, database=None):
        super().__init__(host, user, password, database)
        self.dbCon = DBConnection(host, user, password, database)

    # Insert data into a specified table

    def insert_data(self, table: str, data: dict):
        """
        Insert data into the specified table.
        Args:
            dbCon.get_connection: The database connection object.
            table (str): The name of the table to insert data into.
            data (dict): A dictionary containing the data to be inserted.
        Returns:
            bool: True if insertion was successful, False otherwise.
        """
        try:
            connection = self.dbCon.get_connection()
            cursor = connection.cursor()
            if table == 'request':
                sql = f"INSERT INTO {table} (userID, health, taste, context, modelName) VALUES (%s, %s, %s, %s, %s)"
                values = (
                    data['userID'],
                    data['health'],
                    data['taste'],
                    data['context'],
                    data['modelName']
                )
            elif table == 'response':
                sql = f"INSERT INTO {table} (recommendationID, userID, food_drink_name, explaination, score) VALUES (%s, %s, %s, %s, %s)"
                values = (
                    data['recommendationID'],
                    data['userID'],
                    data['food_drink_name'],
                    data['explaination'],
                    data['score']
                )
            else:
                raise Exception("Unknown table name")

            cursor.execute(sql, values)
            connection.commit()
            cursor.close()
            connection.close()
            return True
        except mysql.connector.Error as err:
            print(f"Connection Error: {err}")
            return False
        except KeyError as e:
            print(f"Missing field: {e}")
            return False

    # Query data from a specified table

    def db_query_table(self, column, table):
        """
        Query data from the specified table.
        Args:
            dbCon.get_connection: The database connection object.
            column (str): The column(s) to retrieve.
            table (str): The name of the table to query data from.
        Returns:
            list: A list of tuples containing the queried data.
        """
        try:
            connection = self.dbCon.get_connection()
            cursor = connection.cursor()
            cursor.execute(
                """SELECT {column} FROM {table}""".format(
                    column=column, table=table)
            )
            results = cursor.fetchall()
            cursor.close()
            connection.close()
            return results
        except mysql.connector.Error as err:
            return f"Error: {err}"


# if __name__ == "__main__":
#     db_interact = InteractDB()

#     # # Test insert_data function
#     # test_data = {
#     #     'userID': 'U001',
#     #     'health': 'Béo phì',
#     #     'taste': 'Đắng',
#     #     'context': 'Sau khi vận động mạnh',
#     #     'modelName': 'Qwen2.5-1.5B_LoRA'
#     # }
#     # column = 'userID, health, taste, context, modelName'
#     # table = 'request'
#     # insert_result = insert_data(
#     #     connection,
#     #     table,
#     #     test_data
#     # )
#     # print("Insert Result:", insert_result)

#     # Test db_query_table function
#     column = '*'
#     table = 'request'
#     query_result = db_interact.db_query_table(
#         column,
#         table
#     )
