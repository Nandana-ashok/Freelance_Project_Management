from django.shortcuts import render,get_object_or_404
from django.db.models import Q
from rest_framework.views import APIView
from rest_framework.response import Response
from freelance.serializers import UserSerializer,ProjectRequestSerializer,ProjectRequestStatusSerializer,ProjectSerializer,ProjectMemberSerializer,ProjectManagerSerializer,TaskSerializer,TaskStatusSerializer
from django.contrib.auth.models import User
from freelance.models import ProjectDb,ProjectMembersDb,ProjectRequestDb,TaskDb
from rest_framework import permissions
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework.exceptions import PermissionDenied
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import status
from django.db import transaction

# Create your views here.


class SignupView(APIView):

    permission_classes = [permissions.AllowAny]

    def post(self,request):

        form_data = request.data
        serializer = UserSerializer(data=form_data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(data=serializer.data,status=status.HTTP_201_CREATED)
        


class UserListRetrieveDeleteView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    def get(self,request):
            
            if request.user.is_staff:
               qs = User.objects.all()
               serializer = UserSerializer(qs,many=True)
            else:
                qs = request.user
                serializer = UserSerializer(qs)
            
            return Response(data=serializer.data)


    def delete(self, request, pk):
        
        if not request.user.is_staff and request.user.pk != pk:
           raise PermissionDenied("You can only delete your own account.")

        user = get_object_or_404(User, id=pk)
        user.delete()
        return Response({"Message": "User deleted successfully..."})

class ProjectRequestCreateListView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    def get(self,request):

        if request.user.is_staff:
            requests = ProjectRequestDb.objects.all()
        else:
            requests = ProjectRequestDb.objects.filter(client=request.user)
        serializer_instance = ProjectRequestSerializer(requests,many=True)
        return Response(data=serializer_instance.data)

    def post(self,request):

        if not request.user.is_staff:
            serializer_instance = ProjectRequestSerializer(data=request.data)
            serializer_instance.is_valid(raise_exception=True)
            serializer_instance.save(client=request.user)
            return Response(data={
                "Message": "Client submitted request successfully...",
                "Request":serializer_instance.data
            },
            status=status.HTTP_201_CREATED
            )
        raise PermissionDenied("Only client can make requests..")


class ProjectRequestUpdateView(APIView):
    permission_classes = [ permissions.IsAuthenticated]

    def patch(self,request,id):

        client_request = get_object_or_404(ProjectRequestDb,id=id)
        if not request.user.is_staff:
            raise PermissionDenied("Access Denied...")
        if not client_request.status == 'pending':
            raise PermissionDenied("Access Denied...")

        serializer_instance = ProjectRequestStatusSerializer(client_request,data=request.data)
        serializer_instance.is_valid(raise_exception=True)

        new_status = serializer_instance.validated_data['status']
        with transaction.atomic():
            serializer_instance.save(project_manager=request.user)
        
            if new_status == 'accepted':
               ProjectDb.objects.create(
                project_request = client_request,
                project_manager = request.user,
                client = client_request.client, 
                title = client_request.title,
                description = client_request.description,
                requirements = client_request.requirements,
                budget = client_request.budget,
                start_date = client_request.expected_start_date,
                end_date = client_request.expected_end_date,

                )
               message="Request accepted and project record created.."
            else:
               message="Request rejected..."
            return Response({"Message":message})
    
        
class ProjectRequestDeleteView(APIView):

    permission_classes = [permissions.IsAuthenticated]
    def patch(self,request,id):
        client_request = get_object_or_404(ProjectRequestDb,id=id)
        if client_request.client != request.user :
            raise PermissionDenied("Access Denied...")
        if client_request.status != "pending":
            raise PermissionDenied("Access Denied...")
        client_request.status = 'cancelled'
        client_request.save(update_fields=['status'])
        return Response({"Message":"Request cancelled successfully..",
            "Request ID": client_request.id,
            "Status": client_request.status
            })



class ProjectCreateListView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    def get(self,request):
        
        qs = ProjectDb.objects.filter(
             Q(project_manager=request.user) |
             Q(client=request.user) |
             Q(members__user=request.user)).distinct()
        
        serializer_instance = ProjectSerializer(qs,many=True)
        return Response(data=serializer_instance.data)


class ProjectRetrieveUpdateDeleteView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    def get(self,request,pk):

        project_object = get_object_or_404(ProjectDb,id=pk)

        is_client = request.user == project_object.client
        is_manager = request.user == project_object.project_manager
        is_member = ProjectMembersDb.objects.filter(
            project=project_object,user=request.user).exists()

        if not (is_client or is_manager or is_member):
             raise PermissionDenied("Access Denied...")

        serializer_instance = ProjectSerializer(project_object)
        return Response(data=serializer_instance.data)

    def put(self,request,pk):

        project_object = get_object_or_404(ProjectDb,id=pk)
        if project_object.project_manager != request.user:

            raise PermissionDenied("Access Denied....")
        else:
            serializer_instance = ProjectSerializer(data=request.data,instance=project_object)
            serializer_instance.is_valid(raise_exception=True)
            serializer_instance.save()
            return Response(data=
                                {
                                    "Message":"Project updated successfully....",
                                    "Updated Project Details":serializer_instance.data
                                }) 
    def patch(self,request,pk):
        project_object = get_object_or_404(ProjectDb,id=pk)
        if project_object.project_manager != request.user:
           raise PermissionDenied("Access Denied....")
        else:
            serializer_instance = ProjectSerializer(data=request.data,instance=project_object,partial=True)
            serializer_instance.is_valid(raise_exception=True)
            serializer_instance.save()
            return Response(data={
                        "Message":"Project updated successfully....",
                        "Updated Project Details":serializer_instance.data
                                        }) 


    def delete(self,request,pk):

        project_object = get_object_or_404(ProjectDb,id=pk)
        if project_object.project_manager == request.user:

            project_object.delete()
            return Response({"Message":"Project deleted successfully..."})
        raise PermissionDenied("Access Denied...")

class ProjectMemberListCreateDeleteView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    def get(self,request,id):

        project = get_object_or_404(ProjectDb,id=id)

        is_project_manager = request.user == project.project_manager
        is_members = ProjectMembersDb.objects.filter(project=project,user=request.user).exists()
        is_client = request.user == project.client

        if not (is_client or is_project_manager or is_members):
            raise PermissionDenied("Access Denied.")
        
        project_manager_data = ProjectManagerSerializer(project.project_manager).data
        members = ProjectMembersDb.objects.filter(project=project)
        member_serializer = ProjectMemberSerializer(members,many=True)
        
        return Response({
            "Project Manager":project_manager_data,
            "Members" : member_serializer.data
        })
    
    
    def post(self,request,id):

        project = get_object_or_404(ProjectDb,id=id)

        if project.project_manager != request.user :
            raise PermissionDenied("Only project owner can add members...")
        
        member_serializer = ProjectMemberSerializer(data=request.data,context={'project':project})
        member_serializer.is_valid(raise_exception=True)
        member_serializer.save()
        return Response(data={
                "Message":"Member added successfully",
                "Member Details":member_serializer.data
            })
    
    def delete(self,request,id,member_id):

        project = get_object_or_404(ProjectDb,id=id)

        if project.project_manager != request.user:
            raise PermissionDenied("Access Denied...!")

        else:
            member = get_object_or_404(ProjectMembersDb,project=project,id=member_id)
            member.delete()
            return Response({"Message":"Member deleted successfully..."})

class JWT_Logout(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def post(self,request):
        try:
            refresh_token = request.data.get('refresh')
            
            if not refresh_token:
                return Response({"error": "Refresh token is required."},
                          status=status.HTTP_400_BAD_REQUEST)
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({
                "Message":"Logout Successfull...."
            })
        except TokenError:
            return Response({"error": "Invalid or expired refresh token."},
                             status=status.HTTP_400_BAD_REQUEST)

class TaskListCreateView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    def get(self,request):

        tasks = TaskDb.objects.filter(
                  Q(project__client=request.user)|
                  Q(project__project_manager=request.user) |
                  Q(project__members__user=request.user)
                ).distinct()
        serializer_instance = TaskSerializer(tasks,many=True)
        return Response(data=serializer_instance.data)

    def post(self,request):

        project_id = request.data.get('project')
        project = get_object_or_404(ProjectDb,id=project_id)
        if project.project_manager != request.user:
            raise PermissionDenied("Access Denied..!!")
        serializer_instance = TaskSerializer(data=request.data)
        serializer_instance.is_valid(raise_exception=True)
        serializer_instance.save()
        return Response({"Message" : 'Task created successfully....',
                         "Task created":serializer_instance.data
                         }, status = status.HTTP_201_CREATED
                        )

class TaskRetreivalUpdateDeleteView(APIView):

    permission_classes = [permissions.IsAuthenticated]

    def get(self,request,id):

        task = get_object_or_404(TaskDb,id=id)
        is_client = task.project.client == request.user
        is_project_manager = task.project.project_manager == request.user
        is_member = ProjectMembersDb.objects.filter(project=task.project,user=request.user).exists()

        if is_client or is_project_manager or is_member :
           
           serializer_instance  = TaskSerializer(task)
           return Response(data=serializer_instance.data)
        raise PermissionDenied("Access Denied.....")
    
    def patch(self,request,id):
        
        task = get_object_or_404(TaskDb,id=id)
        is_project_manager = task.project.project_manager == request.user

        if not is_project_manager:
            raise PermissionDenied('Only project manager can update the tasks')
        serializer_instance = TaskSerializer(data=request.data,instance=task,partial=True)
        serializer_instance.is_valid(raise_exception=True)
        serializer_instance.save()
        return Response({
            "Message":"Task updated successfully..",
            "Updated data":serializer_instance.data
                         },status=status.HTTP_200_OK)

    def delete(self,request,id):

        task = get_object_or_404(TaskDb,id=id)
        if task.project.project_manager == request.user :
            task.delete()
            return Response({"Message":"Task deleted successfully.."},status=status.HTTP_204_NO_CONTENT)
        raise PermissionDenied("Access Denied...")

class TaskStatusUpdateView(APIView):

    permission_classes = [ permissions.IsAuthenticated]

    def patch(self,request,id):

        task = get_object_or_404(TaskDb,id=id)

        is_project_manager = task.project.project_manager == request.user
        is_member = task.assigned_to == request.user

        if is_project_manager or is_member :
            serializer_instance = TaskStatusSerializer(task,data=request.data)
            serializer_instance.is_valid(raise_exception=True)
            serializer_instance.save()
            return Response({"Message":"Status updated successfully...",
                             "Status":serializer_instance.data },
                            status=status.HTTP_200_OK)
        raise PermissionDenied("Only project manager or assigned member can update the status..")




        


 


    


