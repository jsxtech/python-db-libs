from importlib.util import find_spec
import unittest
from unittest.mock import patch, MagicMock
import runpy
import sys


class TestSQLite(unittest.TestCase):
    @patch('sqlite3.connect')
    def test_sqlite_connection(self, mock_connect):
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = [(1, 'Jaspal', 'jaspal@mail.com')]
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn

        sys.modules.pop('sqlite_example', None)
        runpy.run_module('sqlite_example', run_name='__main__')

        mock_connect.assert_called_once_with(':memory:')
        mock_cursor.execute.assert_called()
        mock_conn.close.assert_called_once()


@unittest.skipUnless(
    find_spec('psycopg2') is not None,
    'psycopg2 not installed'
)
class TestPostgreSQL(unittest.TestCase):
    @patch('psycopg2.connect')
    def test_cursor_close_failure_still_closes_connection(self, connect):
        conn = connect.return_value
        conn.cursor.return_value.close.side_effect = RuntimeError('cursor close')
        with self.assertRaisesRegex(RuntimeError, 'cursor close'):
            runpy.run_module('postgresql_example', run_name='__main__')
        conn.close.assert_called_once()

    @patch('psycopg2.connect')
    def test_postgresql_connection(self, mock_connect):
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn

        sys.modules.pop('postgresql_example', None)
        runpy.run_module('postgresql_example', run_name='__main__')

        mock_connect.assert_called_once()
        mock_cursor.close.assert_called_once()
        mock_conn.commit.assert_called()
        mock_conn.close.assert_called_once()


@unittest.skipUnless(
    find_spec('pymysql') is not None,
    'pymysql not installed'
)
class TestMySQL(unittest.TestCase):
    @patch('pymysql.connect')
    def test_mysql_connection(self, mock_connect):
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn

        sys.modules.pop('mysql_example', None)
        runpy.run_module('mysql_example', run_name='__main__')

        mock_connect.assert_called_once()
        mock_cursor.close.assert_called_once()
        mock_conn.commit.assert_called()
        mock_conn.close.assert_called_once()


@unittest.skipUnless(
    find_spec('redis') is not None,
    'redis not installed'
)
class TestRedis(unittest.TestCase):
    @patch('redis.Redis')
    def test_redis_operations(self, mock_redis_cls):
        mock_client = MagicMock()
        mock_redis_cls.return_value = mock_client

        sys.modules.pop('redis_example', None)
        runpy.run_module('redis_example', run_name='__main__')

        mock_redis_cls.assert_called_once()
        keys = {call.args[0] for call in mock_client.method_calls
                if call[0] in ('set', 'sadd', 'lpush', 'hset')}
        self.assertEqual(len(keys), 5)
        self.assertTrue(all(key.startswith('python-db-libs:') for key in keys))
        mock_client.delete.assert_called_once()
        self.assertEqual(set(mock_client.delete.call_args.args), keys)
        mock_client.close.assert_called_once()


@unittest.skipUnless(
    find_spec('pymongo') is not None,
    'pymongo not installed'
)
class TestMongo(unittest.TestCase):
    @patch.dict('os.environ', MONGO_HOST='db.test', MONGO_PORT='27018')
    @patch('pymongo.MongoClient')
    def test_mongo_connection(self, mock_client):
        mock_instance = MagicMock()
        mock_client.return_value = mock_instance

        sys.modules.pop('mongo_example', None)
        runpy.run_module('mongo_example', run_name='__main__')

        mock_client.assert_called_once_with('db.test', 27018, serverSelectionTimeoutMS=2000)
        collection = mock_instance['my_database']['my_collection']
        collection.insert_one.assert_called_once()
        query = {'_id': collection.insert_one.return_value.inserted_id}
        collection.find.assert_called_once_with(query)
        collection.find_one.assert_called_once_with(query)
        collection.update_one.assert_called_once_with(
            query, {'$set': {'email': 'jaspal_new@mail.com'}}
        )
        collection.delete_one.assert_called_once_with(query)
        mock_instance.close.assert_called_once()


@unittest.skipUnless(
    find_spec('oracledb') is not None,
    'oracledb not installed'
)
class TestOracle(unittest.TestCase):
    @patch('oracledb.connect')
    @patch('oracledb.makedsn')
    def test_oracle_connection(self, mock_makedsn, mock_connect):
        mock_makedsn.return_value = 'dsn'
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = [(1, 'Jaspal', 'jaspal@mail.com')]
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn

        sys.modules.pop('oracle_example', None)
        runpy.run_module('oracle_example', run_name='__main__')

        mock_connect.assert_called_once()
        mock_cursor.execute.assert_called()
        mock_cursor.close.assert_called_once()
        mock_conn.commit.assert_called()
        mock_conn.close.assert_called_once()

    @patch('oracledb.connect')
    @patch('oracledb.makedsn')
    def test_oracle_swallows_ora_00955(self, mock_makedsn, mock_connect):
        """CREATE TABLE raising ORA-00955 (table exists) must be swallowed."""
        import oracledb
        mock_makedsn.return_value = 'dsn'
        mock_conn = MagicMock()
        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = []

        err = oracledb.DatabaseError()
        err.args = (MagicMock(code=955),)
        # First execute (CREATE TABLE) raises 955; subsequent calls succeed.
        mock_cursor.execute.side_effect = [err, None, None]
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn

        sys.modules.pop('oracle_example', None)
        runpy.run_module('oracle_example', run_name='__main__')  # must not raise

        mock_conn.close.assert_called_once()

    @patch('oracledb.connect')
    @patch('oracledb.makedsn')
    def test_oracle_propagates_other_errors(self, mock_makedsn, mock_connect):
        """A non-955 DatabaseError on CREATE TABLE must propagate."""
        import oracledb
        mock_makedsn.return_value = 'dsn'
        mock_conn = MagicMock()
        mock_cursor = MagicMock()

        err = oracledb.DatabaseError()
        err.args = (MagicMock(code=1017),)  # ORA-01017: invalid credential
        mock_cursor.execute.side_effect = err
        mock_conn.cursor.return_value = mock_cursor
        mock_connect.return_value = mock_conn

        sys.modules.pop('oracle_example', None)
        with self.assertRaises(oracledb.DatabaseError):
            runpy.run_module('oracle_example', run_name='__main__')

        # finally block still closes the connection.
        mock_conn.close.assert_called_once()


@unittest.skipUnless(
    find_spec('cassandra') is not None,
    'cassandra-driver not installed'
)
class TestCassandra(unittest.TestCase):
    @patch('cassandra.cluster.Cluster')
    def test_cassandra_connection(self, mock_cluster_cls):
        mock_cluster = MagicMock()
        mock_session = MagicMock()
        mock_session.execute.return_value = []
        mock_cluster.connect.return_value = mock_session
        mock_cluster_cls.return_value = mock_cluster

        sys.modules.pop('cassandra_example', None)
        runpy.run_module('cassandra_example', run_name='__main__')

        mock_cluster_cls.assert_called_once()
        mock_session.execute.assert_called()
        mock_session.shutdown.assert_called_once()
        mock_cluster.shutdown.assert_called_once()


@unittest.skipUnless(
    find_spec('sqlalchemy') is not None,
    'sqlalchemy not installed'
)
class TestSQLAlchemy(unittest.TestCase):
    """These examples run against in-memory SQLite, so run them for real."""

    def test_sqlalchemy_core_runs(self):
        sys.modules.pop('sqlalchemy_core', None)
        # Should execute end-to-end without raising.
        runpy.run_module('sqlalchemy_core', run_name='__main__')

    def test_sqlalchemy_orm_runs(self):
        sys.modules.pop('sqlalchemy_orm', None)
        # Should execute end-to-end without raising.
        runpy.run_module('sqlalchemy_orm', run_name='__main__')



def test_imports_do_not_connect():
    drivers = {
        'mysql': 'pymysql.connect',
        'postgresql': 'psycopg2.connect',
        'oracle': 'oracledb.connect',
        'mongo': 'pymongo.MongoClient',
        'redis': 'redis.Redis',
        'cassandra': 'cassandra.cluster.Cluster',
    }
    for example, target in drivers.items():
        if find_spec(target.split('.')[0]) is None:
            continue
        with patch(target) as connect:
            runpy.run_module(example + '_example')
            connect.assert_not_called()


if __name__ == '__main__':
    unittest.main()
