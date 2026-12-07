# Deploy Python Indonesia with Argo CD

> Retired: the offline prototype (`extras/`) was removed. For live traffic use
> the Django path in `k8s/manifests-django/README.md`. Below is kept only until
> the static `Application` is cut over.

This workflow packages the offline prototype and serves it with unprivileged
NGINX. It uses the existing private registry and the K3s node labeled
`workload=production`. The Django app and its database have a separate
deployment lifecycle. The Service is internal to the cluster.

## Build and publish

Run all commands from the repository root in a committed checkout. The
Dockerfile regenerates the HTML from `html-source/`.

```sh
image=registry.industrialisasi.com/python-id-web
tag=$(git rev-parse HEAD)
docker login registry.industrialisasi.com
docker build --tag "$image:$tag" extras/offline
docker push "$image:$tag"
```

On the existing Jenkins agent, the same Dockerfile also works with the
platform's rootless BuildKit command. Use the existing registry credential
binding and authenticated build environment described in the
[platform narrative](kubernetes-unified-platform-narrative.md). Set
`image` and `tag` as above, then run this from the workspace root.

```sh
buildctl-daemonless.sh build \
  --frontend dockerfile.v0 \
  --local context=extras/offline \
  --local dockerfile=extras/offline \
  --output "type=image,name=$image:$tag,push=true"
```

## Promote in Git

1. Replace `newTag: set-before-sync` in
   [kustomization.yaml](manifests/kustomization.yaml) with the published tag.
   For an immutable reference, replace that line with
   `digest: sha256:<published-manifest-digest>`.
2. Set `spec.source.repoURL` and `targetRevision` in
   [application.yaml](application.yaml) to the Git repository and branch
   containing `k8s/manifests`. If you keep a separate GitOps repo, put
   those manifests there and set `spec.source.path` to their actual path.
   Configure Argo CD repository access if the repo is private.
3. Run `kubectl kustomize k8s/manifests` and check the rendered image.
   Commit and push the desired state through your normal review process.

## Bootstrap and verify

On the Debian control plane, create the `python-id` namespace once and
provision a `kubernetes.io/dockerconfigjson` Secret named
`registry-credentials` there using credentials authorized to pull the
published image. Keep the Secret contents outside Git. Confirm that the
production node has its expected label with
`sudo kubectl get nodes -L workload`.

After pushing the desired state, apply the Application once from the
checkout with the configured repo URL.

```sh
sudo kubectl apply -f k8s/application.yaml
sudo kubectl -n argocd get application python-id-web
sudo kubectl -n python-id rollout status deployment/python-id-web
sudo kubectl -n python-id port-forward svc/python-id-web 8080:80
```

Open `http://127.0.0.1:8080/` on the machine running the port-forward.
If the control plane is remote, forward that loopback port over SSH from
your workstation. Check that the page says **Python Indonesia** and that
the Acara link opens the event view.

For subsequent releases, publish a new image and promote it by changing the
image reference in Git. Argo CD applies that change automatically and
corrects live drift. To roll back, revert the promotion commit to restore a
previous image reference.

## Sample database

The [database README](database/README.md) explains how to create and seed the standalone PostgreSQL example.
