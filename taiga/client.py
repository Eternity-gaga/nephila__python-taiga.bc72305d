import json

try:
    import requests
    from requests.exceptions import RequestException
    from requests.packages.urllib3.exceptions import InsecureRequestWarning
except ImportError:  # pragma: no cover
    pass

from . import exceptions, utils
from .models import (
    Epics,
    History,
    IssueAttachments,
    IssueAttributes,
    Issues,
    IssueStatuses,
    IssueTypes,
    Milestones,
    Points,
    Priorities,
    Projects,
    Roles,
    Severities,
    SwimLanes,
    TaskAttachments,
    TaskAttributes,
    Tasks,
    TaskStatuses,
    Users,
    UserStories,
    UserStoryAttachments,
    UserStoryAttributes,
    UserStoryStatuses,
    Webhooks,
    WikiLinks,
    WikiPages,
)
from .requestmaker import RequestMaker


class SearchResult:
    count = 0
    tasks = []
    issues = []
    user_stories = []
    wikipages = []
    epics = []


class TaigaAPI:
    """
    TaigaAPI class

    :param host: the host of your Taiga.io instance
    :param token: the token you may provide
    :param token_type: the token type
    :param tls_verify: verify server certificate
    :param auth_type: authentication type identifier
    """

    def __init__(self, host='https://api.taiga.io', token=None, token_type=
        'Bearer', tls_verify=True, auth_type='normal'):
        self.host = host
        self.token = token
        self.token_type = token_type
        self.tls_verify = tls_verify
        self.auth_type = auth_type
        self.token_refresh = None
        self._rm = RequestMaker(self.host, self.token, self.token_type, 
                              self.tls_verify, self.auth_type)
        self._init_resources()

    def _init_resources(self):
        self.projects = Projects(self._rm)
        self.users = Users(self._rm)
        self.issues = Issues(self._rm)
        self.tasks = Tasks(self._rm)
        self.user_stories = UserStories(self._rm)
        self.milestones = Milestones(self._rm)
        self.points = Points(self._rm)
        self.roles = Roles(self._rm)
        self.severities = Severities(self._rm)
        self.priorities = Priorities(self._rm)
        self.issue_statuses = IssueStatuses(self._rm)
        self.task_statuses = TaskStatuses(self._rm)
        self.user_story_statuses = UserStoryStatuses(self._rm)
        self.swimlanes = SwimLanes(self._rm)
        self.issue_types = IssueTypes(self._rm)
        self.issue_attributes = IssueAttributes(self._rm)
        self.task_attributes = TaskAttributes(self._rm)
        self.user_story_attributes = UserStoryAttributes(self._rm)
        self.issue_attachments = IssueAttachments(self._rm)
        self.task_attachments = TaskAttachments(self._rm)
        self.user_story_attachments = UserStoryAttachments(self._rm)
        self.history = History(self._rm)
        self.wiki_pages = WikiPages(self._rm)
        self.wiki_links = WikiLinks(self._rm)
        self.webhooks = Webhooks(self._rm)
        self.epics = Epics(self._rm)

    def me(self):
        """
        Get a :class:`taiga.models.models.User` representing me
        """
        return self.users.get('me')

    def search(self, project, text=''):
        """
        Search in your Taiga.io instance

        :param project: the project id
        :param text: the query of your search
        """
        params = {'project': project, 'text': text}
        search_result = SearchResult()
        response = self._rm.get('/search', params=params)
        data = response.json()
        
        search_result.count = data.get('count', 0)
        search_result.tasks = data.get('tasks', [])
        search_result.issues = data.get('issues', [])
        search_result.user_stories = data.get('userstories', [])
        search_result.wikipages = data.get('wikipages', [])
        search_result.epics = data.get('epics', [])
        
        return search_result

    def auth(self, username, password):
        """
        Authenticate you

        :param username: your username
        :param password: your password
        """
        data = {
            'type': 'normal',
            'username': username,
            'password': password
        }
        response = self._rm.post('/auth', payload=data)
        data = response.json()
        self.token = data['auth_token']
        self.token_refresh = data.get('refresh', None)
        self._rm.token = self.token
        return self.token

    def auth_app(self, app_id, app_secret, auth_code, state=''):
        """
        Authenticate an app

        :param app_id: the app id
        :param app_secret: the app secret
        :param auth_code: the app auth code
        """
        data = {
            'type': 'app',
            'app_id': app_id,
            'app_secret': app_secret,
            'auth_code': auth_code,
            'state': state
        }
        response = self._rm.post('/auth', payload=data)
        data = response.json()
        self.token = data['auth_token']
        self.token_refresh = data.get('refresh', None)
        self._rm.token = self.token
        return self.token

    def refresh_token(self, token_refresh=''):
        """
        Refresh auth token.

        Passing a token_refresh will use passed token, otherwise it will try to use self.token_refresh.

        :param token_refresh: the refresh token to be used to refresh api token
        """
        refresh_token = token_refresh or self.token_refresh
        if not refresh_token:
            raise exceptions.TaigaException('No refresh token available')
            
        data = {
            'refresh': refresh_token
        }
        response = self._rm.post('/auth/refresh', payload=data)
        data = response.json()
        self.token = data['auth_token']
        self.token_refresh = data.get('refresh', None)
        self._rm.token = self.token
        return self.token
