from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Apprenant, Formation, Inscription


class AuthenticatedGestionTestCase(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(
            username='gestionnaire',
            password='test-password-123',
        )
        self.client.force_login(user)


class AuthenticationTests(TestCase):
    def test_dashboard_redirects_anonymous_user_to_login(self):
        response = self.client.get(reverse('gestion:accueil'))

        self.assertRedirects(
            response,
            f"{reverse('gestion:login')}?next={reverse('gestion:accueil')}",
        )

    def test_login_accepts_valid_credentials(self):
        get_user_model().objects.create_user(
            username='gestionnaire',
            password='test-password-123',
        )

        response = self.client.post(reverse('gestion:login'), {
            'username': 'gestionnaire',
            'password': 'test-password-123',
        })

        self.assertRedirects(response, reverse('gestion:accueil'))
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_logout_ends_authenticated_session(self):
        user = get_user_model().objects.create_user(
            username='gestionnaire',
            password='test-password-123',
        )
        self.client.force_login(user)

        response = self.client.post(reverse('gestion:logout'))

        self.assertRedirects(response, reverse('gestion:login'))
        self.assertNotIn('_auth_user_id', self.client.session)


class InscriptionCorbeilleTests(AuthenticatedGestionTestCase):
    def setUp(self):
        super().setUp()
        self.apprenant = Apprenant.objects.create(
            nom='Doe',
            postnom='John',
            prenom='Jane',
            email='jane@example.com',
        )
        self.formation = Formation.objects.create(
            titre='Python',
            date_debut='2026-12-01',
            date_fin='2026-12-31',
        )
        self.inscription = Inscription.objects.create(
            apprenant=self.apprenant,
            formation=self.formation,
        )

    def test_delete_moves_inscription_to_trash(self):
        response = self.client.post(
            reverse('gestion:delete_insc', args=[self.inscription.id])
        )

        self.inscription.refresh_from_db()
        self.assertRedirects(response, reverse('gestion:app'))
        self.assertTrue(self.inscription.is_deleted)
        self.assertIsNotNone(self.inscription.date_suppression)

    def test_restore_restores_inscription(self):
        self.inscription.is_deleted = True
        self.inscription.save(update_fields=['is_deleted'])

        response = self.client.post(
            reverse('gestion:restore_inscription', args=[self.inscription.id])
        )

        self.inscription.refresh_from_db()
        self.assertRedirects(response, reverse('gestion:inscriptions_supprimees'))
        self.assertFalse(self.inscription.is_deleted)
        self.assertIsNone(self.inscription.date_suppression)

    def test_dashboard_shows_stats_shortcuts_and_recent_enrollment(self):
        response = self.client.get(reverse('gestion:accueil'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Apprenants inscrits')
        self.assertContains(response, 'Ajouter un apprenant')
        self.assertContains(response, 'Inscriptions récentes')
        self.assertContains(response, 'Jane Doe')
        self.assertEqual(response.context['apprenants_inscrits'], 1)

    def test_formations_page_displays_catalogue_and_enrollment_count(self):
        response = self.client.get(reverse('gestion:forma'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Nos formations')
        self.assertContains(response, 'Python')
        self.assertContains(response, reverse('gestion:add_forma'))
        self.assertEqual(response.context['formations'][0].nombre_inscrits, 1)

    def test_formation_detail_lists_active_participants(self):
        archived_learner = Apprenant.objects.create(
            nom='Archive',
            postnom='Test',
            prenom='Paul',
            email='archive@example.com',
        )
        Inscription.objects.create(
            apprenant=archived_learner,
            formation=self.formation,
            is_deleted=True,
        )
        response = self.client.get(
            reverse('gestion:formation_detail', args=[self.formation.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Jane Doe John')
        self.assertNotContains(response, 'Paul Archive')
        self.assertEqual(response.context['inscriptions'].count(), 1)

    def test_formation_can_be_updated(self):
        form_response = self.client.get(
            reverse('gestion:update_forma', args=[self.formation.id])
        )
        self.assertEqual(form_response.status_code, 200)
        self.assertContains(form_response, 'Modifier une formation')
        self.assertContains(form_response, 'name="description"')

        response = self.client.post(
            reverse('gestion:update_forma', args=[self.formation.id]),
            {
                'titre': 'Python avancé',
                'description': 'Programme avancé de Python',
                'date_debut': '2026-12-01',
                'date_fin': '2026-12-31',
            },
        )

        self.formation.refresh_from_db()
        self.assertRedirects(response, reverse('gestion:forma'))
        self.assertEqual(self.formation.titre, 'Python avancé')
        self.assertEqual(self.formation.description, 'Programme avancé de Python')

    def test_create_forms_share_the_application_layout(self):
        for route_name in ('gestion:add_app', 'gestion:add_forma', 'gestion:add'):
            with self.subTest(route=route_name):
                response = self.client.get(reverse(route_name))

                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'management-form-card')
                self.assertContains(response, 'Afrinas')
                self.assertNotContains(response, 'gestion/css/form.css')

    def test_edit_learner_form_shows_current_photo_and_upload_field(self):
        self.apprenant.photo = 'photos/jane.png'
        self.apprenant.save(update_fields=['photo'])

        response = self.client.get(
            reverse('gestion:update_app', args=[self.apprenant.id])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Photo actuelle')
        self.assertContains(response, '/media/photos/jane.png')
        self.assertContains(response, 'name="photo"')
