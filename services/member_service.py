from repositories.member_repository import MemberRepository


class MemberService:
    def __init__(self):
        self.repository = MemberRepository()

    def get_dashboard_data(self, member_id):
        return {
            "member": self.repository.get_member(member_id),
            "events": self.repository.get_events(member_id),
            "clubs": self.repository.get_clubs(member_id),
            "available_clubs": self.repository.get_available_clubs(member_id),
            "announcements": self.repository.get_announcements(member_id),
        }

    def get_member(self, member_id):
        return self.repository.get_member(member_id)

    def get_events(self, member_id):
        return self.repository.get_events(member_id)

    def get_clubs(self, member_id):
        return self.repository.get_clubs(member_id)

    def get_available_clubs(self, member_id):
        return self.repository.get_available_clubs(member_id)

    def get_announcements(self, member_id):
        return self.repository.get_announcements(member_id)

    def join_club(self, member_id, club_id):
        return self.repository.join_club(member_id, club_id)

    def register_event(self, member_id, event_id):
        return self.repository.register_event(member_id, event_id)