# Documentation team requirements

## Entities

* Admin \- administrates the system  
* Maintainer \- maintains a set / multiple sets of documentation to be served by the system  
* Reader \- an end user that consumes the documentation  
* The system \- the system itself that orchestrates and enables serving of the documentation  
* Project \- a single collection of documentation to be served by the system  
* Version \- a single version of a set of documentation served by the system

## Requirements

### **Core**

These requirements are needed to provide the functionality expected for current documentation maintainers and consumers of Canonical documentation.

Functional

- [ ] The system serves HTML on specified paths on configured domains (e.g. `ubuntu.com`, `canonical.com`, `snapcraft.io`, `charmhub.io`, `rock.store` , `pkg.store`) in a way that meets the needs of Canonical’s web team.  
- [ ] The system supports serving content produced by the Canonical Sphinx Stack  
- [ ] The system supports serving content provided by additional per-documentation set customisations  
- [ ] The system updates documentation when the source is updated (merge to `main`, or another configured branch or tag, with a successful build triggers served documentation to update)  
- [ ] The system sets an automatic “default” version if none is configured by a maintainer  
  - [ ] The system automatically redirects root paths to a configured default version `ubuntu.com/docs/<project>/` \-\> `ubuntu.com/docs/<project>/<default-version>`  
- [ ] A reader is able to see and select between different versions of the documentation when viewing the documentation  
- [ ] A reader can easily see and download a PDF of the documentation version they are viewing, if a PDF is configured to be served for that version

Configuration

- [ ] A maintainer can easily register a new project to be served on a specific path  
  - [ ] The system prevents conflicting projects from being served  
- [ ] An admin must approve a new project and the path on which it is served  
- [ ] A maintainer can easily configure a new project to connect to a specific Git repository  
- [ ] A maintainer can easily add versions to be served for the project by connecting a branch or tag  
- [ ] A maintainer can easily disable versions to be served for a project  
- [ ] A maintainer can alias versions of served documentation from branch / tag names (e.g. alias: 1.0, branch: release/1.0)  
- [ ] A maintainer can set the language/version schema for their documentation (e.g. `/<project>/`, `/<project>/<version>/`, `/project/language/version/`)  
- [ ] A maintainer can register and configure multiple projects to be served from the same git repository  
- [ ] A maintainer can customise the build process of their documentation using Sphinx Stack supported processes  
- [ ] A maintainer can configure a single branch to serve as the source of a version in multiple projects (e.g. `main` maps to `/<project-1>/docs/` and `/<project-2>/docs/`)  
- [ ] A maintainer can configure the “default” version for their documentation  
- [ ] A maintainer can enable a PDF to be served alongside their HTML documentation versions   
- [ ] A maintainer can easily add redirects to a project  
  - [ ] Version disabled \-\> new version (`ubuntu.com/docs/<project>/1.0` \-\> `ubuntu.com/docs/<project>/1.1`)  
  - [ ] URL path structure change (no version \-\> versioned, language added, etc.)  
  - [ ] Legacy redirects

Access control

- [ ] The system enforces that only specified maintainers can maintain each project  
- [ ] The system prevents unauthorised users from setup, configuration or modification of projects  
- [ ] A maintainer can add another maintainer to a project

Performance

- [ ] The system can support a minimum of 250 projects, with a maximum of 10 versions each  
- [ ] Project builds are picked up and processed within 15 minutes  
- [ ] A maintainer can set up and configure a new version of an existing project to be served within 30 minutes of a successful build

Reliability

- [ ] The system checks and verifies what it is serving  
- [ ] The system can fall back to a previous state  
- [ ] The system is highly available  
- [ ] An admin can force the system to fall back to an unbroken state  
- [ ] The system provides logs and observability accessible to admins of the system  
- [ ] The system sends notifications to Mattermost for visibility when something is broken, or it is not available

Security

- [ ] The system provides a secure way to connect to consume content from GitHub action based builders  
- [ ] The system prevents unauthorized users from direct access to the system  
- [ ] An admin accessing the system directly needs authentication and authorization  
- [ ] A maintainer accessing the system directly needs authentication and authorization

Accessibility

- [ ] The system provides detailed documentation, including steps to transition users to the new solution  
- [ ] The system is able to be accessed easily by authorised users

### **High value**

These requirements provide significant value for teams using the system.

Functional

- [ ] Automation can be set to pick up a new branch or tag that meets a specific regex  
- [ ] Automation can be set to disable a branch of tag if a higher version is deployed by the above  
- [ ] The system identifies which version is being served and provides a contextual banner notifying a user that the version they are using is not the latest / stable version  
  - [ ] A maintainer can disable contextual banners for their project

Configuration

- [ ] A maintainer can select a single version to be “latest”, and a single version to be “stable”  
  - [ ] The system redirects latest / stable versions to the version selected  
- [ ] A maintainer can easily move a project to different locations  
  - [ ] E.g. `ubuntu.com/docs/<project>` to `ubuntu.com/<project>/docs/`  
- [ ] A maintainer can configure automated serving of new tags that meet a specified schema (e.g. major.minor.patch)  
  - [ ] A maintainer can configure automated removal of older tags that have been superseded  
    - [ ] The system prevents disabling older tags marked as “stable”

Reliability

- [ ] A maintainer can configure a version to be “refreshed” or “retried” from the system itself  
- [ ] A maintainer of a project receives a notification if an update for a project they maintain has failed

### **Long term**

These requirements are needed to fully replace Read the Docs.

- [ ] A project can be configured to require users to be logged in  
  - [ ] The system supports limiting read access to users logged in with a Canonical Google account  
  - [ ] The system supports limiting read access to users logged in with an Ubuntu SSO account  
    - [ ] Maintainers can configure which users have access to a read the versions of a project (e.g. configure a list of Ubuntu SSO accounts with access)  
- [ ] Maintainers can enable PR previews for merge requests when replacing RTD (note: this can go into the Sphinx Stack \- but is still required)

