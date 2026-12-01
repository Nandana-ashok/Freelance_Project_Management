from django.contrib.auth.models import User
from rest_framework.serializers import ModelSerializer
from freelance.models import ProjectRequestDb,ProjectDb,ProjectMembersDb,TaskDb
from rest_framework import serializers

class UserSerializer(ModelSerializer):

    class Meta:
        model = User
        fields = ['username','email','password','id']
        extra_kwargs = {'password': {'write_only':True} }

    def create(self,validated_data):
        return User.objects.create_user(**validated_data)


class ProjectRequestSerializer(ModelSerializer):
    class Meta:
        model = ProjectRequestDb
        fields = '__all__'
        read_only_fields = ['id','client','project_manager','status','created_at']

    def validate(self,data):
        start_date = data.get('expected_start_date')
        end_date = data.get('expected_end_date')

        if start_date and end_date and end_date <=start_date:
            raise serializers.ValidationError("Expected end date should not be on or before the expected start date")
        return data

class ProjectRequestStatusSerializer(ModelSerializer):
    class Meta:
        model = ProjectRequestDb
        fields = ['status']

    def validate_status(self,value):
        if value not in ['accepted','rejected']:
            raise serializers.ValidationError("Only accepted or rejected status is allowed...")
        return value

class ProjectSerializer(ModelSerializer):

    class Meta:
        model = ProjectDb
        fields = [
            'id',
            "title",
            "description",
            "requirements",
            "client",
            "project_manager",
            "budget",
            "start_date",
            "end_date",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            'client',
            "project_manager",
            "created_at",
            "updated_at",
        ]

    def validate(self,data):

        start_date = data.get("start_date",self.instance.start_date if self.instance else None)
        end_date = data.get("end_date",self.instance.end_date if self.instance else None)

        if start_date and end_date and end_date < start_date:
            raise serializers.ValidationError(
                    "End date cannot be earlier than start date"
            )
        return data

class ProjectMemberSerializer(ModelSerializer):
   
    username = serializers.CharField(write_only=True)
    member_username = serializers.CharField(source="user.username",read_only=True)
    member_user_id = serializers.IntegerField(source="user.id", read_only=True)

    class Meta:
        model = ProjectMembersDb
        fields = [
            "id",
            "username",
            "member_username",
            "member_user_id",
            "created_at",
        ]
        read_only_fields = [
            "id",
            "created_at",
            "member_username",
            "member_user_id",
        ]

    def validate_username(self, value):
        try:
            user = User.objects.get(username=value)
        except User.DoesNotExist:
            raise serializers.ValidationError("This user is not registered.")

        project = self.context["project"]

        if user == project.project_manager:
            raise serializers.ValidationError("The project owner is already a member.")

        if ProjectMembersDb.objects.filter(project=project, user=user).exists():
            raise serializers.ValidationError("This user is already a project member.")

        return value

    def create(self, validated_data):
        username = validated_data.pop("username")
        user = User.objects.get(username=username)
        project = self.context["project"]

        return ProjectMembersDb.objects.create(project=project,user=user) 


class ProjectManagerSerializer(ModelSerializer):

    class Meta:
        model = User
        fields = ['id','username']

class TaskSerializer(ModelSerializer):

    class Meta:
        model = TaskDb
        fields = ['id','project','title','description','assigned_to','status','due_date','created_at','updated_at']
        read_only_fields = ['id','status','created_at','updated_at']

    def validate(self,data):
        project = data.get('project',self.instance.project if self.instance else None)
        assigned_to = data.get('assigned_to',self.instance.assigned_to if self.instance else None)

        if assigned_to:
            is_member = ProjectMembersDb.objects.filter(project=project,user=assigned_to).exists()
            if  not is_member:
                raise serializers.ValidationError('Assigned user is not a member of the project')
        return data

    def get_fields(self):
       
       fields = super().get_fields()
       if self.instance:
        fields['project'].read_only = True
       return fields

class TaskStatusSerializer(ModelSerializer):

    class Meta:
        model = TaskDb
        fields = ['status']
