# Django on Kubernetes (dynamic + Postgres)

Deploys the live Django catalog (`django/`) with per-request DB queries.
It replaced the retired static prototype (removed `extras/`); keep the old
static `Application` only until cutover, then remove it.

## 1. Build and publish

Run from repo root in a committed checkout. `collectstatic` runs in the image
with a build-only dummy key; runtime requires real secrets.

```sh
image=registry.industrialisasi.com/python-id-django
tag=$(git rev-parse HEAD)
docker login registry.industrialisasi.com
docker build --tag "$image:$tag" -f django/Dockerfile .
docker push "$image:$tag"
```

Rootless BuildKit on Jenkins (same pattern as `k8s/README.md`):

```sh
buildctl-daemonless.sh build \
  --frontend dockerfile.v0 \
  --local context=. \
  --local dockerfile=django \
  --output "type=image,name=$image:$tag,push=true"
```

## 2. Secrets (outside Git)

```sh
sudo kubectl create namespace python-id-django --dry-run=client -o yaml | sudo kubectl apply -f -
sudo kubectl -n python-id-django create secret generic python-id-django-secret \
  --from-literal=django-secret-key="$(openssl rand -hex 32)" \
  --from-literal=postgres-db=pythonid \
  --from-literal=postgres-user=pythonid \
  --from-literal=postgres-password='set-via-vault' \
  --from-literal=postgres-host='postgres-host' \
  --from-literal=postgres-port=5432
# registry pull secret must exist in this namespace too:
sudo kubectl -n python-id-django get secret registry-credentials || echo "copy registry-credentials here"
```

`migrate` runs as an initContainer before `web` starts. No separate Job to apply.

## 3. Promote in Git

1. Replace `newTag: set-before-sync` in `k8s/manifests-django/kustomization.yaml`.
2. Set `spec.source.repoURL/targetRevision` in `k8s/application-django.yaml` to the Git repo/branch containing `k8s/manifests-django`.
3. `kubectl kustomize k8s/manifests-django` and commit.

## 4. Bootstrap and verify

```sh
sudo kubectl apply -f k8s/application-django.yaml
sudo kubectl -n argocd get application python-id-django
sudo kubectl -n python-id-django rollout status deployment/python-id-django
sudo kubectl -n python-id-django port-forward svc/python-id-django 8080:80
```

Check `http://127.0.0.1:8080/` says Python Indonesia, `/acara/?kota=Kota+Contoh` filters live from Postgres, `/admin/` loads. Roll back by reverting the promotion commit.
