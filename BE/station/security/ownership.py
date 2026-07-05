from django.shortcuts import get_object_or_404


def get_owned_object_or_404(model, user, owner_field="owner", **lookup):
    owner_lookup = {owner_field: user}
    return get_object_or_404(model, **owner_lookup, **lookup)


class OwnerScopedQuerysetMixin:
    owner_field = "owner"
    staff_bypass = True

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.staff_bypass and self.request.user.is_staff:
            return queryset
        return queryset.filter(**{self.owner_field: self.request.user})
