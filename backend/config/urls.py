from django.urls import path
from . import views
urlpatterns = [path('health/live/', views.live), path('health/ready/', views.ready), path('api/v1/auth/csrf/', views.csrf)]
from accounts import views as a
urlpatterns += [
    path('api/v1/auth/register/student/',a.register,{'role':'STUDENT'}),
    path('api/v1/auth/register/employee/',a.register,{'role':'EMPLOYEE'}),
    path('api/v1/auth/register/teacher/',a.register,{'role':'TEACHER'}),
    path('api/v1/auth/login/',a.sign_in),path('api/v1/auth/logout/',a.sign_out),path('api/v1/auth/me/',a.me),
    path('api/v1/profile/',a.profile),path('api/v1/auth/password/change/',a.change_password),
    path('api/v1/auth/recovery/',a.recovery),path('api/v1/auth/recovery/reset/',a.reset),path('api/v1/catalog/majors/',a.majors),
    path('api/v1/admin/users/',a.users),path('api/v1/admin/users/<int:id>/verify/',a.verify),
    path('api/v1/admin/teacher-reviews/',a.teacher_reviews),path('api/v1/admin/teacher-reviews/<int:id>/review/',a.review_teacher),
    path('api/v1/admin/recovery-requests/',a.recovery_requests),path('api/v1/admin/recovery-requests/<int:id>/review/',a.review_recovery),
]
from university import views as u
urlpatterns += [
    path('api/v1/catalog/sections/',u.sections),path('api/v1/catalog/subsections/',u.subsections),path('api/v1/catalog/teachers/',u.teachers),
    path('api/v1/responsibility-requests/',u.requests_dispatch),path('api/v1/admin/responsibility-items/<int:id>/review/',u.review),
    path('api/v1/admin/majors/',u.major_create),path('api/v1/admin/majors/<int:id>/',u.major_update),
    path('api/v1/admin/sections/',u.section_create),path('api/v1/admin/sections/<int:id>/',u.section_update),
    path('api/v1/admin/subsections/',u.subsection_create),path('api/v1/admin/subsections/<int:id>/',u.subsection_update),
    path('api/v1/admin/subsections/<int:id>/replace/',u.replace),
]
