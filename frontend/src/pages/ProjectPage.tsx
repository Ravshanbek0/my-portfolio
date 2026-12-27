import { useParams } from 'react-router-dom'
import { hasCase, hasDetails, projectsSorted } from '../data'
import { CaseStudy } from './CaseStudy'
import { ProjectDetails } from './ProjectDetails'

/**
 * `/<til>/projects/:slug`: asosiy loyihada case study, case study'siz loyihada tushuntirish sahifasi.
 * Ikkalasi ham yo'q bo'lsa `CaseStudy` 404 ko'rsatadi.
 */
export function ProjectPage() {
  const { slug } = useParams()
  const project = projectsSorted.find((p) => p.slug === slug)
  if (project && !hasCase(project) && hasDetails(project)) return <ProjectDetails project={project} />
  return <CaseStudy />
}
