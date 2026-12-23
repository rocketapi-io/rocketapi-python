from rocketapi.exceptions import NotFoundException, BadResponseException
from rocketapi.rocketapi import RocketAPI


class InstagramAPI(RocketAPI):
    def __init__(self, token, max_timeout=30):
        """
        Instagram API client.

        Args:
            token (str): Your RocketAPI token (https://rocketapi.io/dashboard/)
            max_timeout (int): Maximum timeout for requests. Please, don't use values lower than 15 seconds, it may cause problems with API.

        For debugging purposes you can use the following variables:
            last_response (dict): contains the last response from the API.
            counter (int): contains the number of requests made in the current session.

        For more information, see documentation: https://docs.rocketapi.io/api/
        """
        self.last_response = None
        self.counter = 0
        self.version = None
        super().__init__(token, max_timeout=max_timeout)

    def request(self, method, data):
        if isinstance(self.version, str):
            data = {**data, "version": self.version}
        response = super().request(method, data)
        self.last_response = response
        self.counter += 1
        if response["status"] == "done":
            if method in ["instagram/media/get_shortcode_by_id", "instagram/media/get_id_by_shortcode"]:
                return response

            if (
                response["response"]["status_code"] == 200
                and str(response["response"].get("content_type") or "").startswith("application/json")
            ):
                return response["response"]["body"]
            elif response["response"]["status_code"] == 404:
                raise NotFoundException("Instagram resource not found")
            else:
                raise BadResponseException(
                    f"Bad response from Instagram ({method}: {response['response']['status_code']})"
                )
        raise BadResponseException(f"Bad response from RocketAPI ({method})")

    def search(self, query):
        """
        Search for a specific user, hashtag or place.

        As of September 2024, we no longer recommend using this method, as it now only returns a maximum of 5 users and leaves the places and hashtags arrays empty. Instead, please use the separate methods:
        - `search_users`
        - `search_hashtags`
        - `search_locations`
        - `search_audios`
        - `search_clips`

        Args:
            query (str): The search query

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/search
        """
        return self.request("instagram/search", {"query": query})

    def get_web_profile_info(self, username):
        """
        Retrieve user web profile information by username.

        Args:
            username (str): Username

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/user/get_web_profile_info
        """
        return self.request(
            "instagram/user/get_web_profile_info", {"username": username}
        )

    def get_user_info(self, username):
        """
        Retrieve user information by username.
        This is an alias for get_web_profile_info.

        Args:
            username (str): Username

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/user/get_web_profile_info
        """
        return self.get_web_profile_info(username)

    def get_user_info_by_username(self, username):
        """
        Retrieve user information by username.

        Please note that the responses from `get_web_profile_info` and `get_user_info_by_username` methods are different.

        Args:
            username (str): Username

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/user/get_info_by_username
        """
        return self.request(
            "instagram/user/get_info_by_username", {"username": username}
        )

    def get_user_info_by_id(self, user_id):
        """
        Retrieve user information by id.

        Args:
            user_id (int): User id

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/user/get_info_by_id
        """
        return self.request("instagram/user/get_info_by_id", {"id": user_id})

    def get_user_media(self, user_id, count=12, max_id=None):
        """
        Retrieve user media by id.

        Args:
            user_id (int): User id
            count (int): Number of media to retrieve (max: 12)
            max_id (str): Use for pagination

        You can use the `max_id` parameter to paginate through the media (take from the `next_max_id` field of the response).

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/user/get_media
        """
        payload = {"id": user_id, "count": count}
        if max_id is not None:
            payload["max_id"] = max_id
        return self.request("instagram/user/get_media", payload)

    def get_user_media_by_username(self, username, count=12, max_id=None):
        """
        Retrieve user media by username.

        Args:
            username (str): Username
            count (int): Number of media to retrieve (max: 12)
            max_id (str): Use for pagination

        You can use the `max_id` parameter to paginate through the media (take from the `next_max_id` field of the response).

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/user/get_media_by_username
        """
        payload = {"username": username, "count": count}
        if max_id is not None:
            payload["max_id"] = max_id
        return self.request("instagram/user/get_media_by_username", payload)

    def get_user_clips(self, user_id, count=12, max_id=None, order=None):
        """
        Retrieve user clips (videos from "Reels" section) by id.

        Args:
            user_id (int): User id
            count (int): Number of media to retrieve (max: 12)
            max_id (str): Use for pagination
            order (int): Sort order: 0 - latest (default), 1 - most viewed

        You can use the `max_id` parameter to paginate through the media (take from the `max_id` (!) field of the response).

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/user/get_clips
        """
        payload = {"id": user_id, "count": count}
        if max_id is not None:
            payload["max_id"] = max_id
        if order is not None:
            payload["order"] = order
        return self.request("instagram/user/get_clips", payload)

    def get_user_guides(self, user_id, max_id=None):
        """
        DEPRECATED - IG has removed guides, so this method no longer returns data.

        Retrieve user guides by id.

        Args:
            user_id (int): User id
            max_id (str): Use for pagination

        You can use the `max_id` parameter to paginate through the media (take from the `next_max_id` field of the response).

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/user/get_guides
        """
        payload = {"id": user_id}
        if max_id is not None:
            payload["max_id"] = max_id
        return self.request("instagram/user/get_guides", payload)

    def get_user_tags(self, user_id, count=12, max_id=None):
        """
        Retrieve user tags by id.

        Args:
            user_id (int): User id
            count (int): Number of media to retrieve (max: 50)
            max_id (str): Use for pagination

        You can use the `max_id` parameter to paginate through the media (take from the `end_cursor` (!) field of the response).

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/user/get_tags
        """
        payload = {"id": user_id, "count": count}
        if max_id is not None:
            payload["max_id"] = max_id
        return self.request("instagram/user/get_tags", payload)

    def get_user_longform(self, user_id, max_id=None):
        """
        Retrieve user long-form videos (the "Features" tab of the profile, media with `product_type=longform`) by id.

        Args:
            user_id (int): User id
            max_id (str): Use for pagination

        You can use the `max_id` parameter to paginate through the media (take from the `next_max_id` field of the response).

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/user/get_longform
        """
        payload = {"id": user_id}
        if max_id is not None:
            payload["max_id"] = max_id
        return self.request("instagram/user/get_longform", payload)

    def get_user_following(self, user_id, count=50, max_id=None):
        """
        Retrieve user following by user id.

        Args:
            user_id (int): User id
            count (int): Number of users to return (max: 50)
            max_id (str): Use for pagination

        You can use the `max_id` parameter to paginate through following (take from the `next_max_id` field of the response).

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/user/get_following
        """
        payload = {"id": user_id, "count": count}
        if max_id is not None:
            payload["max_id"] = max_id
        return self.request("instagram/user/get_following", payload)

    def search_user_following(self, user_id, query):
        """
        Search user following by user id.

        Args:
            user_id (int): User id
            query (str): Search query

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/user/get_following
        """
        return self.request(
            "instagram/user/get_following", {"id": user_id, "query": query}
        )

    def get_user_followers(self, user_id, count=50, max_id=None):
        """
        Retrieve user followers by user id.

        Args:
            user_id (int): User id
            count (int): Number of users to return (max: 50)
            max_id (str): Use for pagination

        You can use the `max_id` parameter to paginate through followers (take from the `next_max_id` field of the response).

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/user/get_followers
        """
        payload = {"id": user_id, "count": count}
        if max_id is not None:
            payload["max_id"] = max_id
        return self.request("instagram/user/get_followers", payload)

    def search_user_followers(self, user_id, query):
        """
        Search user followers by user id.

        Args:
            user_id (int): User id
            query (str): Search query

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/user/get_followers
        """
        return self.request(
            "instagram/user/get_followers", {"id": user_id, "query": query}
        )

    def get_user_stories_bulk(self, user_ids):
        """
        Retrieve user(s) stories by user id(s).
        You can retrieve up to 4 user ids per request.

        Args:
            user_ids (list): List of user ids

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/user/get_stories
        """
        return self.request("instagram/user/get_stories", {"ids": user_ids})

    def get_user_stories(self, user_id):
        """
        Retrieve user stories by user id.

        Args:
            user_id (int): User id

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/user/get_stories
        """
        return self.get_user_stories_bulk([user_id])

    def get_user_highlights(self, user_id):
        """
        Retrieve user highlights by user id.

        Args:
            user_id (int): User id

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/user/get_highlights
        """
        return self.request("instagram/user/get_highlights", {"id": user_id})

    def get_user_live(self, user_id):
        """
        Retrieve user live broadcast by id.

        Args:
            user_id (int): User id

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/user/get_live
        """
        return self.request("instagram/user/get_live", {"id": user_id})

    def get_user_similar_accounts(self, user_id):
        """
        Lookup for user similar accounts by id. Typically, up to 80 accounts will be returned.

        Args:
            user_id (int): User id

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/user/get_similar_accounts
        """
        return self.request("instagram/user/get_similar_accounts", {"id": user_id})

    def get_media_info(self, media_id):
        """
        Retrieve media information by media id.

        Args:
            media_id (int): Media id

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/media/get_info
        """
        return self.request("instagram/media/get_info", {"id": media_id})

    def get_media_info_by_shortcode(self, shortcode):
        """
        Retrieve media information by media shortcode. This method provides the same information as the `get_media_info`.

        Args:
            shortcode (str): Media shortcode

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/media/get_info_by_shortcode
        """
        return self.request(
            "instagram/media/get_info_by_shortcode", {"shortcode": shortcode}
        )

    def get_media_likes_by_shortcode(self, shortcode):
        """
        Retrieve up to 100-200 media likes by media shortcode.

        Args:
            shortcode (str): Media shortcode

        Pagination is not supported for this endpoint.

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/media/get_likes
        """
        payload = {"shortcode": shortcode}
        return self.request("instagram/media/get_likes", payload)

    def get_media_likes(self, shortcode, count=12, max_id=None):
        """
        Retrieve up to 100-200 media likes by media shortcode.
        This is an alias for get_media_likes_by_shortcode.

        Note: The parameters count and max_id are kept for backward compatibility but are no longer supported.

        Args:
            shortcode (str): Media shortcode
            count (int): DEPRECATED - No longer supported
            max_id (str): DEPRECATED - No longer supported

        Pagination is not supported for this endpoint.

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/media/get_likes
        """
        # Ignoring count and max_id parameters as they're no longer supported
        return self.get_media_likes_by_shortcode(shortcode)

    def get_media_likes_by_id(self, media_id):
        """
        Retrieve up to 100-200 media likes by media id.

        Args:
            media_id (int): Media id

        Pagination is not supported for this endpoint.

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/media/get_likes_by_id
        """
        return self.request("instagram/media/get_likes_by_id", {"id": media_id})

    def get_media_comments(
        self, media_id, can_support_threading=True, min_id=None, order=None
    ):
        """
        Retrieve media comments by media id.

        Args:
            media_id (int): Media id
            can_support_threading (bool): Set `False` if you want chronological order
            min_id (str): Use for pagination
            order (int): Comments order: 0 - popular (default), 1 - most recent, 2 - verified, 3 - questions only, 4 - by commenter's follower count. Requires `can_support_threading` to be `True`

        You can use the `min_id` parameter to paginate through comments (take from the `next_min_id` field of the response).

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/media/get_comments
        """
        if order is not None:
            if not can_support_threading:
                raise ValueError("order requires can_support_threading to be True")
            if order not in (0, 1, 2, 3, 4):
                raise ValueError("order must be 0, 1, 2, 3 or 4")
        payload = {"id": media_id, "can_support_threading": can_support_threading}
        if min_id is not None:
            payload["min_id"] = min_id
        if order is not None:
            payload["order"] = order
        return self.request("instagram/media/get_comments", payload)

    def get_media_shortcode_by_id(self, media_id):
        """
        Get media shortcode by media id. This endpoint is provided free of charge.

        Args:
            media_id (int): Media id

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/media/get_shortcode_by_id
        """
        return self.request("instagram/media/get_shortcode_by_id", {"id": media_id})

    def get_media_id_by_shortcode(self, shortcode):
        """
        Get media id by media shortcode. This endpoint is provided free of charge.

        Args:
            shortcode (str): Media shortcode

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/media/get_id_by_shortcode
        """
        return self.request(
            "instagram/media/get_id_by_shortcode", {"shortcode": shortcode}
        )

    def get_media_id_by_share(self, share):
        """
        Get media id by share code (for links like https://www.instagram.com/share/XXXxx356, where XXXxx356 is the share code).

        Args:
            share (str): Share code

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/media/get_id_by_share
        """
        return self.request("instagram/media/get_id_by_share", {"share": share})

    def get_guide_info(self, guide_id):
        """
        DEPRECATED - IG has removed guides, so this method no longer returns data.

        Retrieve guide information by guide id.

        Args:
            guide_id (int): Guide id

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/guide/get_info
        """
        return self.request("instagram/guide/get_info", {"id": guide_id})

    def get_location_info(self, location_id):
        """
        Retrieve location information by location id.

        Args:
            location_id (int): Location id

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/location/get_info
        """
        return self.request("instagram/location/get_info", {"id": location_id})

    def get_location_media(self, location_id, page=None, max_id=None, tab=None):
        """
        Retrieve location media by location id.

        Args:
            location_id (int): Location id
            page (int): Page number
            max_id (str): Use for pagination
            tab (str): Tab name: recent, ranked (default: recent)

        In order to use pagination, you need to use both the `max_id` and `page` parameters. You can obtain these values from the response's `next_page` and `next_max_id` fields.

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/location/get_media
        """
        payload = {"id": location_id}
        if page is not None:
            payload["page"] = page
        if max_id is not None:
            payload["max_id"] = max_id
        if tab is not None:
            payload["tab"] = tab
        return self.request("instagram/location/get_media", payload)

    def get_hashtag_info(self, name):
        """
        Retrieve hashtag information by hashtag name.

        Args:
            name (str): Hashtag name

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/hashtag/get_info
        """
        return self.request("instagram/hashtag/get_info", {"name": name})

    def get_hashtag_media(self, name, page=None, max_id=None, tab=None):
        """
        Retrieve hashtag media by hashtag name.

        Note: The parameters page and tab are kept for backward compatibility but are no longer used.

        Args:
            name (str): Hashtag name
            page (int): DEPRECATED - No longer used
            max_id (str): Use for pagination
            tab (str): DEPRECATED - No longer used (IG removed hashtag tabs)

        In order to use pagination, pass the `next_max_id` value from the previous response as `max_id`.

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/hashtag/get_media
        """
        # Ignoring page and tab parameters as they're no longer used
        payload = {"name": name}
        if max_id is not None:
            payload["max_id"] = max_id
        return self.request("instagram/hashtag/get_media", payload)

    def get_highlight_stories_bulk(self, highlight_ids):
        """
        Retrieve highlight(s) stories by highlight id(s).

        Args:
            highlight_ids (list): Highlight id(s)

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/highlight/get_stories
        """
        return self.request("instagram/highlight/get_stories", {"ids": highlight_ids})

    def get_highlight_stories(self, highlight_id):
        """
        Retrieve highlight stories by highlight id.

        Args:
            highlight_id (int): Highlight id

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/highlight/get_stories
        """
        return self.get_highlight_stories_bulk([highlight_id])

    def get_comment_likes(self, comment_id, max_id=None):
        """
        Retrieve comment likes by comment id.

        All likes are returned in a single response (up to 500).

        Note: The parameter max_id is kept for backward compatibility but is no longer needed.

        Args:
            comment_id (int): Comment id
            max_id (str): DEPRECATED - No longer needed

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/comment/get_likes
        """
        payload = {"id": comment_id}
        if max_id is not None:
            payload["max_id"] = max_id
        return self.request("instagram/comment/get_likes", payload)

    def get_comment_replies(self, comment_id, media_id, max_id=None):
        """
        Retrieve comment replies by comment id and media id.

        Args:
            comment_id (int): Comment id
            media_id (int): Media id
            max_id (str): Use for pagination

        You can use the `max_id` parameter to paginate through replies (take from the `next_min_child_cursor` field of the response; more pages are available while `has_more_head_child_comments` is `True`).

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/comment/get_replies
        """
        payload = {"id": comment_id, "media_id": media_id}
        if max_id is not None:
            payload["max_id"] = max_id
        return self.request("instagram/comment/get_replies", payload)

    def get_audio_media(self, audio_id, max_id=None):
        """
        Retrieve audio media by audio id.

        Args:
            audio_id (int): Audio id
            max_id (str): Use for pagination

        You can use the `max_id` parameter to paginate through media (take from the `next_max_id` field of the response).

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/audio/get_media
        """
        payload = {"id": audio_id}
        if max_id is not None:
            payload["max_id"] = max_id
        return self.request("instagram/audio/get_media", payload)

    def get_audio_media_by_canonical_id(self, audio_canonical_id, max_id=None):
        """
        Retrieve audio media by audio canonical id.

        Args:
            audio_canonical_id (int): Audio canonical id
            max_id (str): Use for pagination

        You can use the `max_id` parameter to paginate through media (take from the `next_max_id` field of the response).

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/audio/get_media_by_canonical_id
        """
        payload = {"id": audio_canonical_id}
        if max_id is not None:
            payload["max_id"] = max_id
        return self.request("instagram/audio/get_media_by_canonical_id", payload)

    def get_live_info(self, broadcast_id):
        """
        Retrieve live information by broadcast id.

        Args:
            broadcast_id (int): Broadcast id

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/live/get_info
        """
        return self.request("instagram/live/get_info", {"id": broadcast_id})

    def get_user_about(self, user_id):
        """
        Obtain user details from «About this Account» section.

        Args:
            user_id (int): User id

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/user/get_about
        """
        return self.request("instagram/user/get_about", {"id": user_id})

    def search_users(self, query):
        """
        Search for a specific user (max 50 results)

        Args:
            query (str): The search query

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/user/search
        """
        return self.request("instagram/user/search", {"query": query})

    def search_hashtags(self, query):
        """
        Search for a specific hashtag (max 20 results)

        Args:
            query (str): The search query

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/hashtag/search
        """
        return self.request("instagram/hashtag/search", {"query": query})

    def search_locations(self, query):
        """
        Search for a specific location (max 20 results)

        Args:
            query (str): The search query

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/location/search
        """
        return self.request("instagram/location/search", {"query": query})

    def search_audios(self, query):
        """
        Search for a specific audio (max 10 results)

        Args:
            query (str): The search query

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/audio/search
        """
        return self.request("instagram/audio/search", {"query": query})

    def search_clips(self, query, max_id=None):
        """
        Search for a specific clip with a caption that includes the query

        Args:
            query (str): The search query
            max_id (str): Use for pagination

        You can use the `max_id` parameter to paginate through the clips (take from the `reels_max_id` field of the response).

        For more information, see documentation: https://docs.rocketapi.io/api/instagram/media/search_clips
        """
        payload = {"query": query}
        if max_id is not None:
            payload["max_id"] = max_id
        return self.request("instagram/media/search_clips", payload)
